#include "routing/config/terminator_factory.hpp"
#include "routing/utils/types.hpp"

#include <json.hpp>
#include <ga/ga.hpp>

#include <functional>
#include <vector>
#include <string>
#include <stdexcept>

namespace routing
{

using Json = nlohmann::json;
using Context = ga::context::TerminationContext<Fitness>;

RuntimeCondition parseCondition(const Json& json) {
    const auto type = json.at("type").get<std::string>();

    if (type == "none") {
        ga::terminate::NoOpTerminator condition {};

        return [condition](const Context& context)
        {
            return condition(context);
        };
    }

    if (type == "fitness_threshold") {
        const auto threshold = json.at("threshold").get<Fitness>();

        ga::terminate::FitnessThreshold condition { threshold };

        return [condition](const Context& context)
        {
            return condition(context);
        };
    }

    if (type == "generation_limit") {
        const auto limit = json.at("limit").get<std::size_t>();

        ga::terminate::GenerationLimit condition { limit };

        return [condition](const Context& context)
        {
            return condition(context);
        };
    }

    if (type == "stagnation_limit") {
        const auto limit = json.at("limit").get<std::size_t>();
        const auto margin = json.at("margin").get<Fitness>();

        ga::terminate::StagnationLimit<Fitness> condition { limit, margin };

        return [condition](const Context& context) mutable
        {
            return condition(context);
        };
    }

    if (type == "any_of" || type == "all_of") {
        std::vector<RuntimeCondition> conditions;

        for (const auto& child : json.at("conditions"))
            conditions.push_back(parseCondition(child));

        if (type == "any_of") {
            return [conditions = std::move(conditions)]
                (const Context& context)
            {
                for (const auto& condition : conditions)
                {
                    if (condition(context))
                        return true;
                }

                return false;
            };
        }
        else {
            return [conditions = std::move(conditions)]
                (const Context& context)
            {
                for (const auto& condition : conditions)
                {
                    if (!condition(context))
                        return false;
                }

                return true;
            };
        }
    }

    throw std::invalid_argument(
        "Unknown termination condition: " + type
    );
}

ga::terminate::TerminationPolicy<RuntimeCondition> makeTerminationPolicy(const std::string& jsonString) {
    auto json = Json::parse(jsonString);

    ga::terminate::TerminationPolicy<RuntimeCondition> policy {
        json.at("max_generations").get<std::size_t>(),
        parseCondition(json.at("condition"))
    };

    return policy;
}

}
