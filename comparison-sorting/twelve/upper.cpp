// SPDX-License-Identifier: Apache-2.0
#include "sorter.hpp"

using namespace average_sort;
int main(int argc, char** argv) try {
    if (argc < 4 || argc > 6)
        return 2;
    int n = std::atoi(argv[1]), h = argc >= 5 ? std::atoi(argv[4]) : -1;
    Word expected = std::strtoull(argv[2], nullptr, 10);
    bool all = argc == 6 && std::string(argv[5]) == "all";
    demand(argc < 6 || all);
    Sorter s(n, argv[3], h);
    auto d = s.digest();
    demand(d.length == expected);
    std::cout << n << " total " << d.length << " low " << d.low << " high " << d.high << " states "
              << s.states();
    std::vector<int> input(n);
    std::iota(input.begin(), input.end(), 0);
    Word samples = 0, actual = 0;
    std::vector<Word> counts(d.high + 1);
    auto hist = s.profile();
    do {
        if (!all) {
            Word rank = samples * d.leaves / 1024;
            std::vector<int> free = input;
            std::iota(free.begin(), free.end(), 0);
            for (auto& x : input) {
                auto i = rank % free.size();
                rank /= free.size();
                x = free[i];
                free.erase(free.begin() + i);
            }
        }
        int real = 0;
        auto [index, steps] = s.order(input, [&](int i, int j) {
            ++real;
            return i < j;
        });
        for (int j = 0; j < n; ++j)
            demand(index[j] < n && input[index[j]] == j);
        demand(steps == real && steps >= d.low && steps <= d.high);
        ++counts[steps];
        actual += steps;
        ++samples;
    } while (all ? std::next_permutation(input.begin(), input.end()) : samples < 1024);
    std::cout << " replay " << samples;
    if (all)
        demand(actual == expected && samples == d.leaves && counts == hist);
    for (int i = d.low; i <= d.high; ++i)
        std::cout << ' ' << i << '=' << hist[i];
    std::cout << '\n';
} catch (std::exception const& error) {
    std::cerr << error.what() << '\n';
    return 1;
}
