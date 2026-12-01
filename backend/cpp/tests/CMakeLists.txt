include(GoogleTest)

add_executable(_ga_core_tests
    unit/operator_factory_test.cpp
    unit/terminator_factory_test.cpp
)

target_include_directories(_ga_core_tests
    PRIVATE
        "${CMAKE_CURRENT_SOURCE_DIR}"
)

target_link_libraries(_ga_core_tests
    PRIVATE
        _ga_core
        GTest::gtest_main
)

gtest_discover_tests(_ga_core_tests
    WORKING_DIRECTORY "${PROJECT_SOURCE_DIR}"
)

set_target_properties(_ga_core_tests
    PROPERTIES 
        FOLDER tests
)
