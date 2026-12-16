// CorrectedSample.cpp
//
// governance-audit Hook の動作確認用サンプルファイル（是正済み版）
// ViolationSample.cpp に含まれていた規約違反をすべて修正した参考実装です。
// このファイルはコンパイル対象外です（test/governance/ は unit/ 以外のため）。

// [是正] .cpp ファイルにインクルードガード不要。
//        ヘッダファイルであれば #pragma once を使う。
//        （ViolationSample.cpp の #ifndef/#define/#endif を削除）

#include <algorithm>
#include <array>
#include <random>
#include <spdlog/spdlog.h>
#include <stdexcept>
#include <string>

// [是正] using namespace std; を削除 → std:: プレフィックスを明示

// [是正] typedef → using エイリアス
using MyInt = int;

// [是正] #define 数値定数 → constexpr
constexpr int MAX_SIZE = 100;
constexpr int BUFFER_LEN = 256;

class CorrectedSample
{
public:
    void demonstrate_corrections()
    {
        // [是正] 裸の new → std::make_unique（RAII・例外安全）
        auto obj = std::make_unique<CorrectedSample>();
        // スコープを外れると自動解放（delete 不要）

        // [是正] NULL → nullptr（型安全）
        CorrectedSample *ptr = nullptr;

        // [是正] C スタイルキャスト → static_cast（型安全・明示的）
        const double d = 3.14;
        const int i = static_cast<int>(d);

        // [是正] system() を削除 → spdlog で代替
        //        system() はコマンドインジェクションのリスクがある（OWASP A03）
        spdlog::info("hello");

        // [是正] strcpy / strcat / sprintf → std::string で安全に操作
        //        バッファオーバーフローのリスクを排除
        std::string dst = "hello";
        dst += "hello";              // strcat 相当
        const std::string out = dst; // sprintf 相当（単純コピー）

        // [是正] rand() / srand() → <random>（暗号論的に安全な疑似乱数）
        std::mt19937 rng(std::random_device{}());
        std::uniform_int_distribution<int> dist(0, 100);
        const int r = dist(rng);

        // [是正] atoi / atof → std::stoi / std::stod（エラー検出可能）
        int val{};
        double fval{};
        try
        {
            val = std::stoi("123");
            fval = std::stod("3.14");
        }
        catch (const std::invalid_argument &e)
        {
            spdlog::error("変換失敗（不正な入力）: {}", e.what());
        }
        catch (const std::out_of_range &e)
        {
            spdlog::error("変換失敗（範囲外）: {}", e.what());
        }

        // [是正] memcpy / memset / memcmp → std::copy / std::fill / std::equal
        std::array<char, BUFFER_LEN> buf1{};
        std::array<char, BUFFER_LEN> buf2{};
        std::copy(buf2.begin(), buf2.end(), buf1.begin());
        std::fill(buf1.begin(), buf1.end(), '\0');
        const bool equal = std::equal(buf1.begin(), buf1.end(), buf2.begin());

        // [是正] void* を削除 → 型付きポインタ、または std::any / std::variant を使う
        //        ここでは用途不明のため削除

        // [是正] printf / fprintf → spdlog（型安全・スレッドセーフ）
        spdlog::info("value = {}", val);
        spdlog::error("error: {}", r);

        // 未使用変数の警告を抑制
        (void)ptr;
        (void)i;
        (void)fval;
        (void)equal;
        (void)out;
    }
};
