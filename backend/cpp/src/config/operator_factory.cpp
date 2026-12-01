#include "routing/config/operator_factory.hpp"
#include "routing/utils/match_operator.hpp"
#include "routing/utils/types.hpp"

#include <json.hpp>
#include <ga/ga.hpp>

#include <string>

namespace routing
{

using Json = nlohmann::json;

ga::Operators<Route> makeOperators(const std::string& jsonString) {
    auto json = Json::parse(jsonString);
    
    // Handle crossover operations
    ga::Crossover<Route> crossover {};

    // Iterate Json objects in crossover json, match to existing crossover_op functions
    for (const auto obj : json.at("crossover"))
    {
        crossover.addOperation(
            utils::MatchOperator::getCrossover(obj.at("type")),
            obj.at("weight")
        );
    }
    
    // Handle mutate operations
    ga::Mutate<Route> mutate {};

    // Iterate Json objects in mutate json, match to existing mutate_op functions
    for (const auto obj : json.at("mutate"))
    {
        mutate.addOperation(
            utils::MatchOperator::getMutate(obj.at("type")),
            obj.at("weight")
        );
    }

    return ga::Operators<Route> {
        crossover,
        mutate
    };
}



}
