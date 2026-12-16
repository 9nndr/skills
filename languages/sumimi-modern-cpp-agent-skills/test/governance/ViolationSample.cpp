// ViolationSample.cpp
//
// governance-audit Hook の動作確認用サンプルファイル
// このファイルはコンパイル対象外です（test/governance/ は unit/ 以外のため）。
// 意図的に規約違反を含んでいます。

// [規約系] #ifndef インクルードガード（#pragma once を使うべき）
#ifndef VIOLATION_SAMPLE_HPP_
#define VIOLATION_SAMPLE_HPP_

#include <cstdio>
#include <cstdlib>
#include <cstring>

// [規約系] using namespace std; 禁止
using namespace std;
using namespace std;  // Hook テスト用追加行
using namespace std;  // Hook テスト用追加行2
using namespace std;  // Hook 動作確認用

// [規約系] typedef 禁止 → using エイリアスを使うべき
typedef int MyInt;

// [規約系] #define 数値定数禁止 → constexpr を使うべき
#define MAX_SIZE 100
#define BUFFER_LEN 256

class ViolationSample {
   public:
    void demonstrate_violations() {
        // [規約系] 裸の new 禁止 → std::make_unique を使うべき
        ViolationSample* obj = new ViolationSample();

        // [規約系] 裸の delete 禁止
        delete obj;

        // [規約系] NULL 禁止 → nullptr を使うべき
        ViolationSample* ptr = NULL;

        // [規約系] C スタイルキャスト禁止 → static_cast を使うべき
        double d = 3.14;
        int i = (int)d;

        // [廃止機能] std::auto_ptr は C++17 で削除済み
        // std::auto_ptr<ViolationSample> ap(new ViolationSample()); // コンパイルエラーになるためコメントアウト

        // [廃止機能] register キーワードは C++17 で削除済み
        // register int reg_var = 0; // コンパイルエラーになるためコメントアウト

        // [セキュリティ] system() はコマンドインジェクションリスク
        system("echo hello");

        // [セキュリティ] gets() はバッファオーバーフローの危険
        // char buf[256]; gets(buf); // 警告のみ、コメントアウト

        // [セキュリティ] strcpy / strcat / sprintf はバッファオーバーフローリスク
        char dst[256];
        char src[] = "hello";
        strcpy(dst, src);
        strcat(dst, src);
        char out[512];
        sprintf(out, "%s", dst);

        // [セキュリティ] rand() / srand() は脆弱な乱数
        srand(42);
        int r = rand();

        // [セキュリティ] atoi はエラー検出不可 → std::stoi を使うべき
        int val = atoi("123");
        double fval = atof("3.14");

        // [スタイル] memcpy / memset は std::copy / std::fill を使うべき
        char buf1[256];
        char buf2[256];
        memcpy(buf1, buf2, 256);
        memset(buf1, 0, 256);
        int cmp = memcmp(buf1, buf2, 256);

        // [スタイル] std::endl は不要な flush → "\n" を使うべき
        // cout << "hello" << std::endl;

        // [スタイル] void* は型安全でない
        void* vp = nullptr;

        // [スタイル] printf / fprintf は禁止 → spdlog を使うべき
        printf("value = %d\n", val);
        fprintf(stderr, "error: %d\n", r);

        // 未使用変数の警告を抑制
        (void)ptr;
        (void)i;
        (void)fval;
        (void)cmp;
        (void)vp;
    }
};

#endif  // VIOLATION_SAMPLE_HPP_
