#ifndef ROUTING_MATCH_OPERATOR_HPP
#define ROUTING_MATCH_OPERATOR_HPP

#include "routing/utils/types.hpp"

#include <ga/ga.hpp>

#include <functional>
#include <string>
#include <unordered_map>

namespace routing::utils
{


class MatchOperator
{
using CrossoverOperation = std::function<Route(const Route&, const Route&, ga::Random&)>;
using MutateOperation    = std::function<Route(const Route&, ga::Random&)>;

public:
    static CrossoverOperation getCrossover(const std::string& funcName) {
        if (auto it = crossover_functions_.find(funcName); it != crossover_functions_.end()) {
            return it->second;
        }
        else {
            throw std::invalid_argument("Crossover: '" + funcName + "' could not be mapped to operation");
        }
    }

    static MutateOperation getMutate(const std::string& funcName) {
        if (auto it = mutate_functions_.find(funcName); it != mutate_functions_.end()) {
            return it->second;
        }
        else {
            throw std::invalid_argument("Mutate: '" + funcName + "' could not be mapped to operation");
        }
    }

private:
    inline static const std::unordered_map<
        std::string, 
        CrossoverOperation
    > crossover_functions_ {
        { "alternating_edge",   ga::crossover_op::alternatingEdge<Route> },
        { "edge_recombination", ga::crossover_op::edgeRecombination<Route> },
        { "order",              ga::crossover_op::order<Route> },
    };

    inline static const std::unordered_map<
        std::string, 
        MutateOperation
    > mutate_functions_ {
        { "insert",     ga::mutate_op::insert<Route> },
        { "inversion",  ga::mutate_op::inversion<Route> },
        { "scramble",   ga::mutate_op::scramble<Route> },
        { "swap",       ga::mutate_op::swap<Route> },
    };
};


}

#endif
