#!/bin/bash

echo "🚀 YouTube字幕分析システム - 環境セットアップ"
echo "="*50

# Python仮想環境を作成
echo "📦 Python仮想環境を作成中..."
python3 -m venv yokohama-election-env

# 仮想環境をアクティベート
echo "🔧 仮想環境をアクティベート中..."
source yokohama-election-env/bin/activate

# pipをアップグレード
echo "⬆️ pipをアップグレード中..."
pip install --upgrade pip

# 必要なライブラリをインストール
echo "📚 必要なライブラリをインストール中..."
pip install -r requirements.txt

echo "✅ 環境セットアップが完了しました！"
echo ""
echo "使用方法:"
echo "1. 仮想環境をアクティベート: source yokohama-election-env/bin/activate"
echo "2. スクリプトを実行: python main.py"
echo ""
echo "仮想環境を終了する場合: deactivate" 