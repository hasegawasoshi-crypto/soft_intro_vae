#!/bin/bash

# --- 利用者が設定する変数 ---

# コピー元の画像ファイルが存在するディレクトリのパス
# 例: SOURCE_DIR="/mnt/c/Users/YourUser/Pictures/source"
SOURCE_DIR="/home/haseg/soft-intro-vae-pytorch/results_custom"

# コピー先のディレクトリのパス（存在しない場合は自動的に作成される）
# 例: DEST_DIR="/mnt/c/Users/YourUser/Pictures/destination"
DEST_DIR="/home/haseg/soft-intro-vae-pytorch/25picture"

# 選択するファイルの数
NUM_FILES=25

# --- スクリプト本体はここから ---

# 1. コピー元ディレクトリの存在を検証する
if [ ! -d "$SOURCE_DIR" ]; then
  echo "エラー: コピー元ディレクトリ '$SOURCE_DIR' が存在しない。" >&2
  exit 1
fi

# 2. コピー先ディレクトリを作成する（既に存在する場合は何もしない）
mkdir -p "$DEST_DIR"

# 3. 画像ファイルを選択し、コピーを実行する
# findコマンドで対象ディレクトリ（サブディレクトリは含まない）から画像ファイルを検索し、
# shufコマンドでランダムに並び替え、-nオプションで指定数だけ抽出し、
# xargsコマンドを介してcpコマンドでファイルをコピーする。
echo "画像ファイルのランダム選択とコピーを開始する..."
find "$SOURCE_DIR" -maxdepth 1 -type f \( \
  -iname "*.jpg" -o \
  -iname "*.jpeg" -o \
  -iname "*.png" -o \
  -iname "*.gif" -o \
  -iname "*.bmp" -o \
  -iname "*.webp" \
  \) | shuf -n "$NUM_FILES" | xargs -I {} cp -v "{}" "$DEST_DIR"

# 4. 処理結果の報告
# 実際にコピーされたファイル数をカウントする
COPIED_COUNT=$(ls -1 "$DEST_DIR" | wc -l)

# コピー元のファイル数が指定数未満であった場合の注意喚起
if [ "$COPIED_COUNT" -lt "$NUM_FILES" ]; then
  if [ "$COPIED_COUNT" -eq 0 ]; then
      echo "注意: コピー元ディレクトリに適合する画像ファイルが見つからなかったため、ファイルはコピーされなかった。"
  else
      echo "注意: コピー元の画像ファイルが$NUM_FILES個未満であったため、$COPIED_COUNT個のファイルのみがコピーされた。"
  fi
fi

echo "処理完了。$COPIED_COUNT個のファイルが '$DEST_DIR' にコピーされた。"