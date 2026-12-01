#include "routing/optimizer.hpp"
#include "routing/config/operator_factory.hpp"
#include "routing/config/terminator_factory.hpp"

#include <ga/ga.hpp>

#include <numeric>

namespace routing
{

// Calculate distance between each route node (circular)
Fitness evaluator(const CostMatrix& distances, const Route& route) {
    Fitness fitness {};

    for (std::size_t i { 1 }; i < route.size(); ++i)
        fitness += distances[route[i - 1]][route[i]];

    fitness += distances[route.back()][route.front()];

    return fitness;
}

// Run ga_cpp genetic algorithm to optimize route
RoutingResult RoutingOptimizer::run(
    ProgressCallback callback
) {
    ga::Operators<Route> operators { makeOperators(operatorsJson) };
    ga::terminate::TerminationPolicy policy { makeTerminationPolicy(terminationJson) };

    // Create a base route with sequential indices
    Route baseRoute(costs.size());
    std::ranges::iota(baseRoute, 0);

    // Port the routing config to ga_cpp config
    ga::Config gaConfig {
        .populationSize { config.populationSize },
        .eliteCount { config.eliteCount },
        .tournamentSize { config.tournamentSize },
        .crossoverRate { config.crossoverRate },
        .callbackInterval { config.callbackInterval }
    };

    // Create a lambda function to evaluate the fitness of a route based on the cost matrix
    auto evalFunc = [this](const Route& route) { return evaluator(this->costs, route); };

    // Create a callback function that will be called during the run which invokes the provided Python callback
    auto wrappedCb = [&callback](const ga::context::CallbackContext<Route, Fitness>& context) {
        callback(
            context.best.sequence,
            context.best.fitness,
            context.generation
        );
    };

    // Initialize ga_cpp objects
    ga::GeneticAlgorithm<Route, Fitness> ga {
        evalFunc,
        operators,
        gaConfig
    };
    ga::RunOptions options {
        .terminator = policy,
        .callback = wrappedCb
    };

    
    ga::Result result { ga.run(
        baseRoute,
        options
    )};

    // Wrap the result in a RoutingResult struct and return it
    return RoutingResult {
        .bestRoute = result.best.sequence,
        .bestCost = result.best.fitness,
        .numGenerations = result.generation
    };
}


}
