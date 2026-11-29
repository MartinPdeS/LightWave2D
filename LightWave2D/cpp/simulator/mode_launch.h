#pragma once
#include <cmath>
#include <vector>
#include "../field_set/field_set.h"

/** Equivalent surface currents on adjacent staggered electric and magnetic lines. */
struct ModeLaunch {
    int axis, direction;
    int64_t plane, start;
    double omega, half_cell_phase;
    std::vector<double> electric, magnetic;

    ModeLaunch(int axis, int direction, int64_t plane, int64_t start, double omega,
               double half_cell_phase, std::vector<double> electric, std::vector<double> magnetic)
        : axis(axis), direction(direction), plane(plane), start(start), omega(omega),
          half_cell_phase(half_cell_phase), electric(std::move(electric)), magnetic(std::move(magnetic)) {}

    void validate(const Config& config) const {
        const int64_t normal_size = axis == 0 ? config.nx : config.ny;
        const int64_t transverse_size = axis == 0 ? config.ny : config.nx;
        if ((axis != 0 && axis != 1) || (direction != 1 && direction != -1) ||
            plane < 1 || plane >= normal_size - 1 || start < 0 || start >= transverse_size ||
            electric.size() != magnetic.size() || electric.size() > static_cast<size_t>(transverse_size - start))
            throw pybind11::value_error("Invalid guided-mode injection plane.");
    }

    void add_magnetic(const Config& config, FieldSet& fields) const {
        auto h = axis == 0 ? fields.get_Hy_rw() : fields.get_Hx_rw();
        const auto edge = plane - (direction > 0 ? 1 : 0);
        const double phase = std::cos(omega * (config.time - config.dt));
        for (size_t j = 0; j < magnetic.size(); ++j) {
            auto& cell = axis == 0 ? h(edge, start+j) : h(start+j, edge);
            cell += magnetic[j] * phase;
        }
    }

    void add_electric(const Config& config, FieldSet& fields) const {
        auto ez = fields.get_Ez_rw();
        const double phase = std::cos(omega * (config.time - config.dt / 2) + half_cell_phase);
        for (size_t j = 0; j < electric.size(); ++j) {
            auto& cell = axis == 0 ? ez(plane, start+j) : ez(start+j, plane);
            cell += electric[j] * phase;
        }
    }
};
