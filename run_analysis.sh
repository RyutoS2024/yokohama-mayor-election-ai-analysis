#!/bin/bash

echo "🎬 YouTube字幕分析システムを開始します"
echo "="*50

# 仮想環境が存在するかチェック
if [ ! -d "yokohama-election-env" ]; then
    echo "❌ 仮想環境が見つかりません"
    echo "まず setup_env.sh を実行して環境をセットアップしてください"
    exit 1
fi

# 仮想環境をアクティベート
echo "🔧 仮想環境をアクティベート中..."
source yokohama-election-env/bin/activate

# 環境変数ファイルが存在するかチェック
if [ ! -f ".env" ]; then
    echo "⚠️ .envファイルが見つかりません"
    echo "OpenAI APIキーを設定してください:"
    echo "echo 'OPENAI_API_KEY=your_api_key_here' > .env"
    exit 1
fi

# 分析を実行
echo "🚀 分析を開始します..."
python main.py

# 仮想環境を終了
deactivate

echo "✅ 処理が完了しました！" 