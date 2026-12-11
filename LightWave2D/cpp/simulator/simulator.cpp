#include "simulator.h"
#include "cpml.h"
#include <limits>

// FieldSet owns disjoint, contiguous arrays for the lifetime of this call.
// After updating H on row i, all differences that read the old E on row i
// are complete. Consume that row while it is still in cache.
static void advance_lossless(const Config &grid, FieldSet &fields, double magnetic_step, const std::vector<double> &electric, bool uniform) {
    auto *__restrict e = fields.Ez.mutable_data();
    auto *__restrict hx = fields.Hx.mutable_data();
    auto *__restrict hy = fields.Hy.mutable_data();
    const auto columns = grid.ny;
    const double inverse_x = 1 / grid.dx;
    const double inverse_y = 1 / grid.dy;
    const double mx = magnetic_step * inverse_x;
    const double my = magnetic_step * inverse_y;

    // Compute the shared Hy faces before either neighboring tile writes E.
    constexpr int64_t rows = 32;
    const double coefficient = electric.front();

#pragma omp parallel if (grid.nx * columns >= 90000)
    {
#pragma omp for schedule(static)
        for (int64_t boundary = rows; boundary < grid.nx; boundary += rows)
            for (auto k = (boundary - 1) * columns; k < boundary * columns; ++k)
                hy[k] += mx * (e[k + columns] - e[k]);

#pragma omp for schedule(static)
        for (int64_t first = 0; first < grid.nx; first += rows) {
            const auto stop = std::min(first + rows, grid.nx);

            for (auto row = first; row < stop; ++row) {
                const auto start = row * columns;
                const auto end = start + columns - 1;

                if (row + 1 < stop) {
                    for (auto k = start; k < end; ++k) {
                        hx[k] -= my * (e[k + 1] - e[k]);
                        hy[k] += mx * (e[k + columns] - e[k]);
                    }

                    hy[end] += mx * (e[end + columns] - e[end]);
                } else {
                    for (auto k = start; k < end; ++k)
                        hx[k] -= my * (e[k + 1] - e[k]);
                }

                if (row == 0 || row == grid.nx - 1)
                    continue;

                if (uniform)
                    for (auto k = start + 1; k < end; ++k)
                        e[k] += coefficient * ((hy[k] - hy[k - columns]) * inverse_x - (hx[k] - hx[k - 1]) * inverse_y);
                else
                    for (auto k = start + 1; k < end; ++k)
                        e[k] += electric[k] * ((hy[k] - hy[k - columns]) * inverse_x - (hx[k] - hx[k - 1]) * inverse_y);
            }
        }
    }
}

void FDTDSimulator::update_magnetic_fields(FieldSet &field_set) {
    const auto *__restrict e = field_set.Ez.data();
    auto *__restrict hx = field_set.Hx.mutable_data();
    auto *__restrict hy = field_set.Hy.mutable_data();
    const auto columns = config.ny;

#pragma omp parallel for if (config.nx * columns >= 90000)
    for (int64_t row = 0; row < config.nx; ++row) {
        const auto start = row * columns;

        for (auto k = start; k < start + columns - 1; ++k)
            hx[k] -= magnetic_y[k] * (e[k + 1] - e[k]);

        if (row + 1 < config.nx)
            for (auto k = start; k < start + columns; ++k)
                hy[k] += magnetic_x[k] * (e[k + columns] - e[k]);
    }
}

void FDTDSimulator::apply_kerr_effect(FieldSet &field_set) {
    // Get mutable references to the z electric field
    py_ref_rw<double, 2> Ez_rw = field_set.get_Ez_rw();

    // Get read-only references to the permittivity
    py_ref_r<double, 2> epsilon_r = mesh_set.get_epsilon_r();
    py_ref_r<double, 2> n2_r = mesh_set.get_n2_r();

#pragma omp parallel for collapse(2)
    for (int64_t i = 1; i < config.nx - 1; ++i) {
        for (int64_t j = 1; j < config.ny - 1; ++j) {
            double intensity = Ez_rw(i, j) * Ez_rw(i, j);
            double nonlinear_epsilon = epsilon_r(i, j) + n2_r(i, j) * intensity;
            Ez_rw(i, j) *= (config.dt / nonlinear_epsilon);
        }
    }
}

void FDTDSimulator::apply_second_harmonic_generation(FieldSet &field_set) {
    // Get mutable references to the z electric field
    py_ref_rw<double, 2> Ez_rw = field_set.get_Ez_rw();
    py_ref_r<double, 2> gamma_r = mesh_set.get_gamma_r();

#pragma omp parallel for collapse(2)
    for (int64_t i = 0; i < config.nx; ++i) {
        for (int64_t j = 0; j < config.ny; ++j) {
            double intensity = Ez_rw(i, j) * Ez_rw(i, j);
            Ez_rw(i, j) += gamma_r(i, j) * intensity * config.dt;
        }
    }
}

void FDTDSimulator::update_electric_field(FieldSet &field_set) {
    auto *__restrict e = field_set.Ez.mutable_data();
    const auto *__restrict hx = field_set.Hx.data();
    const auto *__restrict hy = field_set.Hy.data();
    const auto columns = config.ny;
    const double inverse_x = 1 / config.dx;
    const double inverse_y = 1 / config.dy;

#pragma omp parallel for if (config.nx * columns >= 90000)
    for (int64_t row = 1; row < config.nx - 1; ++row)
        for (auto k = row * columns + 1; k < (row + 1) * columns - 1; ++k)
            e[k] += electric[k] * ((hy[k] - hy[k - columns]) * inverse_x - (hx[k] - hx[k - 1]) * inverse_y);
}

void FDTDSimulator::apply_absorption(FieldSet &field_set) {
    auto *__restrict e = field_set.Ez.mutable_data();

#pragma omp parallel for if (config.nx * config.ny >= 90000)
    for (int64_t k = 0; k < config.nx * config.ny; ++k)
        e[k] *= absorption[k];
}

void FDTDSimulator::prepare_coefficients(bool has_modes) {
    const size_t size = config.nx * config.ny;
    electric.resize(size);
    nonlinear = false;
    bool conducting = false;
    const auto gamma = mesh_set.get_gamma_r();
    const auto epsilon = mesh_set.get_epsilon_r();
    const auto sigma_x = mesh_set.get_sigma_x_r();
    const auto sigma_y = mesh_set.get_sigma_y_r();

    for (int64_t i = 0; i < config.nx; ++i)
        for (int64_t j = 0; j < config.ny; ++j) {
            nonlinear |= gamma(i, j) != 0;
            conducting |= sigma_x(i, j) != 0 || sigma_y(i, j) != 0;
            electric[i * config.ny + j] = config.dt / epsilon(i, j);
        }

    absorption.resize(conducting ? size : 0);

    if (!conducting && !cpml_width && !has_modes)
        return;

    magnetic_x.resize(size);
    magnetic_y.resize(size);
    const double magnetic = config.dt / mesh_set.mu;

    for (int64_t i = 0; i < config.nx; ++i)
        for (int64_t j = 0; j < config.ny; ++j) {
            const size_t index = i * config.ny + j;

            magnetic_x[index] = magnetic * (1 - sigma_x(i, j) * magnetic / 2) / config.dx;
            magnetic_y[index] = magnetic * (1 - sigma_y(i, j) * magnetic / 2) / config.dy;

            if (conducting)
                absorption[index] = std::clamp(1 - (sigma_x(i, j) + sigma_y(i, j)) * electric[index] / 2, 0.0, 1.0);
        }
}

void FDTDSimulator::update_field(py_ref_rw<double, 3> &Ez_time_r, FieldSet &field_set, const int64_t record_every) {
    if (config.iteration % record_every != 0)
        return;

    const int64_t frame = config.iteration / record_every;

    if (frame >= Ez_time_r.shape(0))
        return;

    // Get reference to the electric field
    py_ref_r<double, 2> Ez_r = field_set.get_Ez_r();

    for (int64_t i = 0; i < config.nx; ++i)
        for (int64_t j = 0; j < config.ny; ++j)
            Ez_time_r(frame, i, j) = Ez_r(i, j);
}

void FDTDSimulator::update_detectors(py_ref_rw<double, 2> &detector_data_r, py_ref_r<int64_t, 2> &detector_indexes_r, FieldSet &field_set, const int64_t record_every) {
    if (config.iteration % record_every != 0)
        return;

    const int64_t frame = config.iteration / record_every;

    if (frame >= detector_data_r.shape(0))
        return;

    py_ref_r<double, 2> Ez_r = field_set.get_Ez_r();

    for (int64_t detector = 0; detector < detector_indexes_r.shape(0); ++detector)
        detector_data_r(frame, detector) = Ez_r(detector_indexes_r(detector, 0), detector_indexes_r(detector, 1));
}

void FDTDSimulator::run(pybind11::array_t<double> Ez_time, const int64_t record_every, pybind11::array_t<double> detector_data, pybind11::array_t<int64_t> detector_indexes, int64_t detector_every, std::vector<FieldMapAccumulator> maps, const std::vector<ModeLaunch> &modes) {
    for (const auto &map : maps)
        map.validate(config);

    for (const auto &mode : modes)
        mode.validate(config);

    if (record_every < 1 || detector_every < 0)
        throw pybind11::value_error("Recording intervals must be positive.");

    if (detector_every == 0)
        detector_every = record_every;

    if (monitor_data.ndim() != 3 || monitor_data.shape(2) != 2 || monitor_indexes.ndim() != 2 || monitor_indexes.shape(1) != 3 || monitor_data.shape(1) != monitor_indexes.shape(0))
        throw pybind11::value_error("Invalid monitor buffer shapes.");

    auto monitors = monitor_data.mutable_unchecked<3>();
    auto locations = monitor_indexes.unchecked<2>();
    const int64_t points = locations.shape(0);

    if (points && monitors.shape(0) != (static_cast<int64_t>(config.time_stamp.size()) + detector_every - 1) / detector_every)
        throw pybind11::value_error("Invalid monitor sample count.");

    for (int64_t p = 0; p < points; ++p)
        if (locations(p, 0) < 1 || locations(p, 0) >= config.nx - 1 || locations(p, 1) < 1 || locations(p, 1) >= config.ny - 1 || locations(p, 2) < 0 || locations(p, 2) > 1)
            throw pybind11::value_error("Invalid monitor index or axis.");

    std::vector<double> previous_e(points);

    py_ref_rw<double, 3> Ez_time_r = Ez_time.mutable_unchecked<3>();
    py_ref_rw<double, 2> detector_data_r = detector_data.mutable_unchecked<2>();
    py_ref_r<int64_t, 2> detector_indexes_r = detector_indexes.unchecked<2>();

    if (config.nx < 2 || config.ny < 2 || config.nx > std::numeric_limits<int64_t>::max() / config.ny / static_cast<int64_t>(sizeof(double)))
        throw pybind11::value_error("Invalid grid dimensions.");

    if (cpml_width < 0 || cpml_width > (std::min(config.nx, config.ny) - 3) / 2 || !std::isfinite(reference_speed) || reference_speed <= 0)
        throw pybind11::value_error("CPML requires positive speed and space for three interior cells.");

    for (const auto *mesh : {&mesh_set.epsilon, &mesh_set.gamma, &mesh_set.sigma_x, &mesh_set.sigma_y})
        if (mesh->ndim() != 2 || mesh->shape(0) != config.nx || mesh->shape(1) != config.ny)
            throw pybind11::value_error("Material meshes must match the grid shape.");

    FieldSet field_set(this->config);
    prepare_coefficients(!modes.empty());
    const double magnetic_step = config.dt / mesh_set.mu;
    CpmlAxis x(cpml_width, config.ny, reference_speed * config.dt / config.dx);
    CpmlAxis y(cpml_width, config.nx, reference_speed * config.dt / config.dy);

    const bool fused = !cpml_width && modes.empty() && absorption.empty();
    const bool uniform = fused && std::all_of(electric.begin(), electric.end(), [&](double value) { return value == electric.front(); });

    // Time-stepping loop
    for (size_t iteration = 0; iteration < this->config.time_stamp.size(); ++iteration) {
        const bool sample_monitors = iteration % detector_every == 0;

        if (sample_monitors) {
            auto Ez = field_set.get_Ez_r();

            for (int64_t p = 0; p < points; ++p)
                previous_e[p] = Ez(locations(p, 0), locations(p, 1));
        }

        if (fused)
            advance_lossless(config, field_set, magnetic_step, electric, uniform);
        else {
            update_magnetic_fields(field_set);

            if (cpml_width) {
                x.correct<true, false>(config, field_set, magnetic_step, electric);
                y.correct<false, false>(config, field_set, magnetic_step, electric);
            }

            for (const auto &mode : modes)
                mode.add_magnetic(config, field_set);

            update_electric_field(field_set);

            if (cpml_width) {
                x.correct<true, true>(config, field_set, magnetic_step, electric);
                y.correct<false, true>(config, field_set, magnetic_step, electric);
            }
        }

        if (nonlinear)
            apply_second_harmonic_generation(field_set);

        if (!absorption.empty())
            apply_absorption(field_set);

        // Add source contributions to the electric field Ez
        for (auto &source : sources)
            source->add_to_field(config, field_set);

        for (const auto &mode : modes)
            mode.add_electric(config, field_set);

        for (auto &map : maps)
            map.sample(config, field_set);

        // Update the field data for the current time step
        this->update_field(Ez_time_r, field_set, record_every);
        this->update_detectors(detector_data_r, detector_indexes_r, field_set, detector_every);

        if (sample_monitors) {
            auto Ez = field_set.get_Ez_r();
            auto Hx = field_set.get_Hx_rw();
            auto Hy = field_set.get_Hy_rw();
            const int64_t frame = iteration / detector_every;

            for (int64_t p = 0; p < points; ++p) {
                const int64_t i = locations(p, 0), j = locations(p, 1);
                // Center E in time on H's half-step and H in space on Ez.
                monitors(frame, p, 0) = .5 * (previous_e[p] + Ez(i, j));
                monitors(frame, p, 1) = locations(p, 2) == 0 ? -.5 * (Hy(i - 1, j) + Hy(i, j)) : .5 * (Hx(i, j - 1) + Hx(i, j));
            }
        }

        // Do not advance beyond the final stored timestamp.
        if (iteration + 1 < this->config.time_stamp.size())
            config.next();
    }
}
