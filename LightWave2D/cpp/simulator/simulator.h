#pragma once

#include <algorithm>
#include <memory>
#include <pybind11/numpy.h>
#include <pybind11/pybind11.h>
#include <pybind11/stl.h>
#include <vector>

#include "../config/config.h"
#include "../field_set/field_set.h"
#include "../mesh_set/mesh_set.h"
#include "../source/source.h"
#include "field_map.h"
#include "mode_launch.h"

/**
 * @brief Native Yee-scheme two-dimensional FDTD time integrator.
 *
 * The Python binding configures validated SI arrays, source objects, output
 * buffers, and detector indexes before invoking @ref run.
 */
class FDTDSimulator {
public:
    FDTDSimulator() {};

    /// Update the magnetic fields Hx and Hy using Maxwell's equations.
    void update_magnetic_fields(FieldSet &field_set);

    /// Apply Kerr nonlinearity to the electric field Ez.
    void apply_kerr_effect(FieldSet &field_set);

    /// Apply Second-Harmonic Generation (SHG) to the electric field Ez.
    void apply_second_harmonic_generation(FieldSet &field_set);

    /// Update the electric field Ez using Maxwell's equations.
    void update_electric_field(FieldSet &field_set);

    /// Apply absorption to the electric field Ez.
    void apply_absorption(FieldSet &field_set);

    /// Update the field data at a specific time step.
    void update_field(py_ref_rw<double, 3> &Ez_time_r, FieldSet &field_set, const int64_t record_every);

    void update_detectors(py_ref_rw<double, 2> &detector_data_r, py_ref_r<int64_t, 2> &detector_indexes_r, FieldSet &field_set, const int64_t record_every);

    /** @brief Replace the source list used for subsequent integration runs. */
    void set_sources(const std::vector<std::shared_ptr<BaseSource>> &sources) {
        this->sources = sources;
    }

    /** @brief Set validated SI grid spacing, dimensions, and time samples. */
    void set_config(const double dt, const double dx, const double dy, const size_t nx, const size_t ny, const std::vector<double> &time_stamp) {
        this->config = Config(dx, dy, dt, nx, ny, time_stamp);
    }

    void set_geometry_mesh(const pybind11::array_t<double> &epsilon, const pybind11::array_t<double> &n2, const pybind11::array_t<double> &gamma, const pybind11::array_t<double> &sigma_x, const pybind11::array_t<double> &sigma_y, const double mu_0) {
        this->mesh_set = MeshSet(epsilon, n2, gamma, mu_0, sigma_x, sigma_y);
    }

    void set_cpml(int64_t thickness, double speed) {
        cpml_width = thickness;
        reference_speed = speed;
    }

    /// Run the full FDTD simulation.
    void run(pybind11::array_t<double> Ez_time, const int64_t record_every, pybind11::array_t<double> detector_data, pybind11::array_t<int64_t> detector_indexes, int64_t detector_every = 0, std::vector<FieldMapAccumulator> maps = {}, const std::vector<ModeLaunch> &modes = {});

    void set_monitors(pybind11::array_t<double> data, pybind11::array_t<int64_t> indexes) {
        monitor_data = data;
        monitor_indexes = indexes;
    }

private:
    pybind11::array_t<double> monitor_data{std::vector<pybind11::ssize_t>{0, 0, 2}};
    pybind11::array_t<int64_t> monitor_indexes{std::vector<pybind11::ssize_t>{0, 3}};

    void prepare_coefficients(bool has_modes);

    int64_t cpml_width = 0;
    double reference_speed = 1;
    bool nonlinear = false;
    std::vector<double> electric, magnetic_x, magnetic_y, absorption;
    Config config;
    MeshSet mesh_set;
    std::vector<std::shared_ptr<BaseSource>> sources;
};
