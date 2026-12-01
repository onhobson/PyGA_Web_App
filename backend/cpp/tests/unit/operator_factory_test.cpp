#include "routing/config/operator_factory.hpp"

#include <gtest/gtest.h>


TEST(OperatorFactoryTest, CreatesCallableOperatorsFromJson)
{
    const auto operators = routing::makeOperators(R"({
        "crossover": [{"type": "order", "weight": 1.0}],
        "mutate": [{"type": "swap", "weight": 1.0}]
    })");

    const routing::Route first { 0, 1, 2, 3, 4 };
    const routing::Route second { 4, 3, 2, 1, 0 };

    ga::Random crossoverRng { 123 };
    const auto child = operators.crossover(first, second, crossoverRng);
    EXPECT_TRUE(std::is_permutation(first.begin(), first.end(),
                                    child.begin(), child.end()));

    ga::Random mutateRng{123};
    const auto mutated = operators.mutate(first, mutateRng);
    EXPECT_TRUE(std::is_permutation(first.begin(), first.end(),
                                    mutated.begin(), mutated.end()));
}

TEST(OperatorFactoryTest, MatchesOperatorCorrectly)
{
    const auto operators = routing::makeOperators(R"({
        "crossover": [{"type": "alternating_edge", "weight": 1.0}],
        "mutate": [{"type": "insert", "weight": 1.0}]
    })");

    const routing::Route first { 0, 1, 2, 3, 4 };
    const routing::Route second { 4, 3, 2, 1, 0 };

    ga::Random actualCrossoverRng { 123 };
    const auto actualChild =
        operators.crossover(first, second, actualCrossoverRng);

    ga::Random expectedCrossoverRng { 123 };
    (void)expectedCrossoverRng.get<double>(0.0, 1.0); // Discard selector's draw
    const auto expectedChild {
        ga::crossover_op::alternatingEdge<routing::Route>(
            first, second, expectedCrossoverRng
    )};

    EXPECT_EQ(actualChild, expectedChild);

    ga::Random actualMutateRng { 456 };
    const auto actualMutated = operators.mutate(first, actualMutateRng);

    ga::Random expectedMutateRng { 456 };
    (void)expectedMutateRng.get<double>(0.0, 1.0); // Discard selector's draw
    const auto expectedMutated {
        ga::mutate_op::insert<routing::Route>(first, expectedMutateRng) 
    };

    EXPECT_EQ(actualMutated, expectedMutated);
}

TEST(OperatorFactoryTest, MatchesMultipleOperatorsCorrectly)
{
    constexpr std::size_t iter { 200 };

    const auto operators = routing::makeOperators(R"({
        "crossover": [{"type": "alternating_edge", "weight": 1.0},{"type": "order", "weight": 0.5}],
        "mutate": [{"type": "insert", "weight": 1.0},{"type": "swap", "weight": 3.0}]
    })");

    const routing::Route first { 0, 1, 2, 3, 4, 5, 6, 7 };
    const routing::Route second { 7, 6, 5, 4, 3, 2, 1, 0 };

    std::vector<int> counts(2, 0);

    for (std::size_t i { 0 }; i < iter; ++i)
    {
        const auto seed { static_cast<std::mt19937::result_type>(i) };
        
        ga::Random actualCrossoverRng { seed };
        const auto actualChild =
            operators.crossover(first, second, actualCrossoverRng);

        ga::Random AEXRng { seed };
        (void)AEXRng.get<double>(0.0, 1.0); // Discard selector's draw
        const auto AEXChild {
            ga::crossover_op::alternatingEdge<routing::Route>(
                first, second, AEXRng
        )};

        ga::Random OXRng { seed };
        (void)OXRng.get<double>(0.0, 1.0); // Discard selector's draw
        const auto OXChild {
            ga::crossover_op::order<routing::Route>(
                first, second, OXRng
        )};
        
        if (actualChild == AEXChild)
            ++counts[0];
        else if (actualChild == OXChild)
            ++counts[1];
        else
            ASSERT_FALSE("Actual child did not match either crossover operation");
    }

    EXPECT_NEAR(counts[0] / static_cast<double>(iter), 0.66, 0.1 );
    EXPECT_NEAR(counts[1] / static_cast<double>(iter), 0.33, 0.1 );


    counts[0] = 0;
    counts[1] = 0;

    for (std::size_t i { 0 }; i < iter; ++i)
    {
        const auto seed { static_cast<std::mt19937::result_type>(i) };
        
        ga::Random actualMutateRng { seed };
        const auto actualChild =
            operators.mutate(first, actualMutateRng);

        ga::Random insertRng { seed };
        (void)insertRng.get<double>(0.0, 1.0); // Discard selector's draw
        const auto insertChild {
            ga::mutate_op::insert<routing::Route>(
                first, insertRng
        )};

        ga::Random swapRng { seed };
        (void)swapRng.get<double>(0.0, 1.0); // Discard selector's draw
        const auto swapChild {
            ga::mutate_op::swap<routing::Route>(
                first, swapRng
        )};
        
        if (actualChild == insertChild)
            ++counts[0];
        else if (actualChild == swapChild)
            ++counts[1];
        else
            ASSERT_FALSE("Actual child did not match either crossover operation");
    }

    EXPECT_NEAR(counts[0] / static_cast<double>(iter), 0.25, 0.1 );
    EXPECT_NEAR(counts[1] / static_cast<double>(iter), 0.75, 0.1 );
}
