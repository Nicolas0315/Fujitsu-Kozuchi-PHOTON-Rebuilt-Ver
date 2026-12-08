// Equations and circuit: Yuki Obuchi, "Six AND Gates Beat Seven".
// Source revision and scope are documented in README.ja.md in this directory.
#include <array>
#include <iostream>

using Input = std::array<unsigned, 6>;
using Output = std::array<unsigned, 5>;

Output quadratic_map(const Input& input) {
    const auto [a, b, c, d, e, f] = input;
    return {
        (a&b) ^ (a&c) ^ (a&d),
        (a&c) ^ (a&d) ^ (c&d),
        (a&b) ^ (a&c) ^ (b&c) ^ (b&d) ^ (c&d),
        (a&c) ^ (b&c) ^ (a&d) ^ (c&d) ^ (a&e) ^ (c&e) ^ (d&e) ^ (b&f) ^ (d&f),
        (a&c) ^ (b&c) ^ (a&d) ^ (a&e) ^ (b&e) ^ (d&e) ^ (d&f)
    };
}

Output six_and_circuit(const Input& input) {
    const auto [x1, x2, x3, x4, x5, x6] = input;
    const auto g1 = (x2 ^ x3 ^ x4) & (x1 ^ x2 ^ x3 ^ x4);
    const auto g2 = (x1 ^ x4) & (x3 ^ x4);
    const auto g3 = (x1 ^ x2 ^ x4) & (x1 ^ x3 ^ x4);
    const auto a = g1 ^ g2 ^ x2 ^ x3 ^ x5;
    const auto b = g3 ^ x1 ^ x2 ^ x6;
    const auto g4 = a & b;
    const auto g5 = (a ^ x2 ^ x4) & (b ^ x1 ^ x3 ^ x4);
    const auto g6 = (a ^ x4) & (b ^ x1 ^ x2 ^ x4);
    return {
        g1 ^ x2 ^ x3 ^ x4,
        g2 ^ x4,
        g3 ^ x1 ^ x4,
        g4 ^ g5 ^ g3 ^ x1 ^ x2 ^ x4,
        g4 ^ g6 ^ g1 ^ g2 ^ g3 ^ x1 ^ x2 ^ x3 ^ x4
    };
}

int main() {
    for (unsigned mask = 0; mask < 64; ++mask) {
        Input input{};
        for (unsigned bit = 0; bit < input.size(); ++bit) {
            input[bit] = (mask >> bit) & 1u;
        }
        const auto expected = quadratic_map(input);
        const auto actual = six_and_circuit(input);
        for (unsigned i = 0; i < expected.size(); ++i) {
            if (actual[i] != expected[i]) {
                std::cerr << "input mask " << mask << ", q" << i + 1 << ": expected "
                          << expected[i] << ", got " << actual[i] << '\n';
                return 1;
            }
        }
    }
    std::cout << "64 inputs x 5 outputs matched\n";
}
