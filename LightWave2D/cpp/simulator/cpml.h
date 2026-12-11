#pragma once

#include "../field_set/field_set.h"
#include <cmath>
#include <vector>

// One axis of a complex-frequency-shifted convolutional PML (kappa = 1).
// Each layer owns only its two edge strips. Both axes contribute in corners.
class CpmlAxis {
    struct Layer {
        double decay, drive;
        std::vector<double> memory;

        Layer(double depth, double courant, int64_t width, int64_t length) : memory(2 * length) {
            // Cubic grading, nominal round-trip amplitude exp(-12).
            const double rate = 24 * courant * depth * depth * depth / width;
            const double shift = 0.02 * courant * (1 - depth);
            decay = std::exp(-(rate + shift));
            drive = rate * std::expm1(-(rate + shift)) / (rate + shift);
        }
    };

    std::vector<Layer> magnetic, electric;

public:
    CpmlAxis(int64_t width, int64_t length, double courant) {
        for (int64_t offset = 0; offset < width; ++offset) {
            magnetic.emplace_back(1 - (offset + 0.5) / width, courant, width, length);

            if (offset > 0)
                electric.emplace_back(1 - double(offset) / width, courant, width, length);
        }
    }

    template <bool along_x, bool update_e> void correct(const Config &grid, FieldSet &fields, double magnetic_step, const std::vector<double> &electric_step) {
        auto &layers = update_e ? electric : magnetic;
        const int64_t length = along_x ? grid.ny : grid.nx;
        const int64_t extent = along_x ? grid.nx : grid.ny;
        const int64_t stride = along_x ? grid.ny : 1;
        const double scale = (along_x ? 1.0 : -1.0) / (along_x ? grid.dx : grid.dy);
        auto *e = fields.Ez.mutable_data();
        auto *h = along_x ? fields.Hy.mutable_data() : fields.Hx.mutable_data();
        const auto *source = update_e ? h : e;
        auto *destination = update_e ? e : h;

        for (size_t layer = 0; layer < layers.size(); ++layer) {
            auto &profile = layers[layer];

            for (int side = 0; side < 2; ++side) {
                const int64_t coordinate = side ? extent - 2 - layer : layer + update_e;
                auto *history = profile.memory.data() + side * length;

                for (int64_t tangent = update_e; tangent < length - update_e; ++tangent) {
                    const auto index = along_x ? coordinate * grid.ny + tangent : tangent * grid.ny + coordinate;
                    const auto left = update_e ? index - stride : index;
                    const double derivative = scale * (source[left + stride] - source[left]);
                    history[tangent] = profile.decay * history[tangent] + profile.drive * derivative;
                    destination[index] += (update_e ? electric_step[index] : magnetic_step) * history[tangent];
                }
            }
        }
    }
};
