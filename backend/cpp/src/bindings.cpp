#include "routing/optimizer.hpp"
#include "routing/result.hpp"
#include "routing/utils/types.hpp"

#include <nanobind/nanobind.h>
#include <nanobind/stl/function.h>
#include <nanobind/stl/string.h>
#include <nanobind/stl/vector.h>


namespace nb = nanobind;
using namespace nb::literals;


NB_MODULE(_ga_bindings, m) {
    nb::class_<routing::RoutingOptimizer>(m, "RoutingOptimizer")
        .def(nb::init<routing::CostMatrix, routing::RoutingConfig, std::string, std::string>(),
            "cost_matrix"_a, "config"_a, "operators_json"_a, "terminators_json"_a
        );
        // .def("optimize", &routing::RoutingOptimizer::run,
        //     nb::call_guard<nb::gil_scoped_release>()
        // );

    nb::class_<routing::RoutingResult>(m, "RoutingResult")
        .def(nb::init<>())
        .def(nb::init<routing::Route, routing::Fitness, std::size_t>())
        .def("__repr__", 
            [](const routing::RoutingResult& r) { 
                std::string s { "Sequence: " };

                for (std::size_t n : r.bestRoute)
                    s.append(std::to_string(n) + " ");
                s.append("\nCost: " + std::to_string(r.bestCost) + "\nGeneration: " + std::to_string(r.numGenerations));

                return s;
        })
        .def_ro("route", &routing::RoutingResult::bestRoute)
        .def_ro("cost", &routing::RoutingResult::bestCost)
        .def_ro("generation", &routing::RoutingResult::numGenerations);

    nb::class_<routing::RoutingConfig>(m, "RoutingConfig")
        .def(nb::init<>())
        .def(nb::init<std::size_t, std::size_t, std::size_t, std::size_t, double>(),
            "population_size"_a, "elite_count"_a, "tournament_size"_a, "callback_interval"_a,
            "crossover_rate"_a
        );

    m.def("optimize", [](routing::RoutingOptimizer& opt, nb::callable callback) {
        auto wrappedCb = [&callback](const routing::Route& bestRoute, routing::Fitness bestCost, std::size_t generation) {
            nb::gil_scoped_acquire gil;
            callback(
                bestRoute,
                bestCost,
                generation
            );
        };

        return opt.run(wrappedCb); 
        }, nb::call_guard<nb::gil_scoped_release>()
    );
}
