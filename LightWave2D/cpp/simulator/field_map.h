#pragma once
#include <complex>
#include <vector>
#include <pybind11/complex.h>
#include "../field_set/field_set.h"

/** Accumulate a rectangular, one-sided Fourier map from every electric update. */
struct FieldMapAccumulator {
    using Buffer = pybind11::array_t<std::complex<double>, pybind11::array::c_style>;
    int64_t x0, y0;
    std::vector<double> omega;
    Buffer amplitude;

    FieldMapAccumulator(int64_t x0, int64_t y0, std::vector<double> omega, Buffer amplitude)
        : x0(x0), y0(y0), omega(std::move(omega)), amplitude(std::move(amplitude)) {}

    void validate(const Config& config) const {
        if (amplitude.ndim() != 3 || !amplitude.writeable() ||
            amplitude.shape(0) != static_cast<int64_t>(omega.size()) ||
            x0 < 0 || y0 < 0 || amplitude.shape(1) > config.nx - x0 ||
            amplitude.shape(2) > config.ny - y0)
            throw pybind11::value_error("Invalid field-map region or output shape.");
    }

    void sample(const Config& config, FieldSet& fields) {
        auto ez = fields.get_Ez_r();
        auto output = amplitude.mutable_unchecked<3>();
        const double scale = 2.0 / config.time_stamp.size();
        for (int64_t k = 0; k < output.shape(0); ++k) {
            const auto weight = std::polar(scale, -omega[k] * config.time);
            for (int64_t i = 0; i < output.shape(1); ++i)
                for (int64_t j = 0; j < output.shape(2); ++j)
                    output(k, i, j) += weight * ez(x0 + i, y0 + j);
        }
    }
};
