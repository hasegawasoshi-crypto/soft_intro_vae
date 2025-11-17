#!/bin/bash

# ==============================================================================
# 指定されたディレクトリ以下の、特定の拡張子を持つファイルからテキストを抽出し、
# 一つのファイルに統合するスクリプト (特定ディレクトリを除外する再帰的処理版)
# ==============================================================================

# 出力ファイル名を変数として定義する
OUTPUT_FILE="combined_document.txt"

# 依存コマンド 'pandoc' の存在を確認する
if ! command -v pandoc &> /dev/null; then
    echo "エラー: このスクリプトの実行には 'pandoc' が必須である。" >&2
    echo "'sudo apt update && sudo apt install pandoc' を実行してインストールせよ。" >&2
    exit 1
fi

# スクリプト実行時に既存の出力ファイルがあれば、その内容を空にする
> "${OUTPUT_FILE}"

echo "テキスト抽出処理を開始する..."

# findコマンドで対象ファイルを再帰的に検索する。
# ただし、'.venv' ディレクトリは -prune を用いて探索対象から除外する。
# また、出力ファイル自身も処理対象から除外する。
find . -path './.venv' -prune -o -name "${OUTPUT_FILE}" -prune -o -type f \( \
    -name "*.txt"  -o -name "*.html" -o -name "*.xml" -o -name "*.md"   \
    -o -name "*.rtf"  -o -name "*.docx" -o -name "*.odt" -o -name "*.py"   \
    -o -name "*.cpp"  -o -name "*.java" -o -name "*.sh"                   \
\) | while IFS= read -r file
do
    # 読み取り権限を確認する
    if [ -r "${file}" ]; then

        echo "処理中: ${file}"

        # ===== 抽出元ファイル名の書き込み =====
        echo "==================== FILE: ${file} ====================" >> "${OUTPUT_FILE}"
        echo "" >> "${OUTPUT_FILE}"

        # ===== ファイル内容の抽出と書き込み =====
        extension="${file##*.}"
        extension_lower=$(echo "$extension" | tr '[:upper:]' '[:lower:]')

        case "${extension_lower}" in
            txt|html|xml|md|py|cpp|java|sh)
                cat "${file}" >> "${OUTPUT_FILE}"
                ;;
            docx)
                pandoc --from docx --to plain "${file}" >> "${OUTPUT_FILE}"
                ;;
            odt)
                pandoc --from odt --to plain "${file}" >> "${OUTPUT_FILE}"
                ;;
            rtf)
                pandoc --from rtf --to plain "${file}" >> "${OUTPUT_FILE}"
                ;;
            *)
                echo "警告: 未定義の拡張子 (${extension}) のため、標準的なテキストとして処理を試みる。" >> "${OUTPUT_FILE}"
                cat "${file}" >> "${OUTPUT_FILE}"
                ;;
        esac

        echo -e "\n" >> "${OUTPUT_FILE}"

    fi
done

echo "全ての処理が完了した。出力ファイル: ${OUTPUT_FILE}"