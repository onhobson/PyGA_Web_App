#include "routing/config/terminator_factory.hpp"

#include <gtest/gtest.h>

namespace
{
    // { generation, fitness }
    using Context = ga::context::TerminationContext<routing::Fitness>;
}

TEST(TerminatorFactoryTest, CreatesTerminationPolicy)
{
    auto policy = routing::makeTerminationPolicy(R"({
        "max_generations": 50,
        "condition": {"type": "fitness_threshold","threshold": 50.0}
    })");

    EXPECT_FALSE(policy(Context{ 0, 100.0 }));
    EXPECT_FALSE(policy(Context{ 30, 55.0 }));
    EXPECT_TRUE (policy(Context{ 60, 100.0 }));
    EXPECT_TRUE (policy(Context{ 0, 40.0 }));
    EXPECT_TRUE (policy(Context{ 100, 20.0 }));
}

TEST(TerminatorFactoryTest, CreateTerminationPolicyWithOnlyMaxGenerations)
{
    auto policy100 = routing::makeTerminationPolicy(R"({
        "max_generations": 100,
        "condition": {"type": "none"}    
    })");

    EXPECT_FALSE(policy100(Context{ 0, 0.0 }));
    EXPECT_FALSE(policy100(Context{ 99, 0.0 }));
    EXPECT_TRUE (policy100(Context{ 100, 0.0 }));
    EXPECT_TRUE (policy100(Context{ 10000, 0.0 }));

    auto policy2252 = routing::makeTerminationPolicy(R"({
        "max_generations": 2252,
        "condition": {"type": "none"}    
    })");
    
    EXPECT_FALSE(policy100(Context{ 0, 0.0 }));
    EXPECT_FALSE(policy100(Context{ 2251, 0.0 }));
    EXPECT_TRUE (policy100(Context{ 2252, 0.0 }));
    EXPECT_TRUE (policy100(Context{ 10000, 0.0 }));
}

TEST(TerminatorFactoryTest, CreatesTerminationPolicyWithAggregate)
{
    auto policy = routing::makeTerminationPolicy(R"({
        "max_generations": 1000,
        "condition": {
            "type": "all_of",
            "conditions": [
                {"type": "fitness_threshold","threshold": 50.0},
                {"type": "generation_limit","limit": 500}
            ]
        }
    })");

    EXPECT_FALSE(policy(Context{ 100, 100.0 }));
    EXPECT_FALSE(policy(Context{ 900, 100.0 }));
    EXPECT_FALSE(policy(Context{ 450, 20.0 }));
    EXPECT_TRUE (policy(Context{ 520, 20.0 }));
    EXPECT_TRUE (policy(Context{ 1000, 100.0 }));
    EXPECT_TRUE (policy(Context{ 2000, 20.0 }));
}

TEST(TerminatorFactoryTest, CreatesTerminationPolicyWithDoubleAggregate)
{
    const auto makePolicy = [] {
        return routing::makeTerminationPolicy(R"({
            "max_generations": 1000,
            "condition": {
                "type": "all_of",
                "conditions": [
                    {"type": "fitness_threshold","threshold": 50.0},
                    {
                        "type": "any_of",
                        "conditions": [
                            {"type": "generation_limit","limit": 300},
                            {"type": "stagnation_limit","limit": 50,"margin": 5.0}
                        ]
                    }
                ]
            }
        })");
    };

    for (const bool fitnessMet : { false, true })
    {
        for (const bool generationMet : { false, true })
        {
            for (const bool stagnationMet : { false, true })
            {
                auto policy = makePolicy();

                const auto primingCalls = stagnationMet ? 51 : 50;
                for (int i = 0; i < primingCalls; ++i)
                    EXPECT_FALSE(policy(Context{ 0, 0.0 }));

                const auto context = Context{
                    generationMet ? 300u : 299u,
                    fitnessMet ? 50.0 : 60.0
                };
                EXPECT_EQ(policy(context), fitnessMet && (generationMet || stagnationMet));
            }
        }
    }
}


