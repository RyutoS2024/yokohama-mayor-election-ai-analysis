# 横浜市長選挙候補者のAI分析

YouTube動画から字幕を抽出し、OpenAI GPTを使用して政治演説の内容を分析し、有権者向けの投票参考レポートを作成するシステムです。

## 機能

- YouTube動画の字幕自動抽出
- 字幕テキストの自然な文章への整形
- OpenAI GPTによる政治演説内容分析
- YouTubeコメント欄の分析
- 候補者政策の分析
- 3つの分析結果を統合した有権者向け総合レポート生成

## セットアップ

### 1. 環境セットアップ

```bash
# セットアップスクリプトを実行
chmod +x setup_env.sh
./setup_env.sh
```

### 2. OpenAI APIキーの設定

```bash
# .envファイルを作成
echo 'OPENAI_API_KEY=your_api_key_here' > .env
```

## 使用方法

### 自動実行（推奨）

```bash
# 実行スクリプトを実行
chmod +x run_analysis.sh
./run_analysis.sh
```

### 手動実行

```bash
# 仮想環境をアクティベート
source yokohama-election-env/bin/activate

# 字幕分析を実行
python scripts/subtitle_analyzer.py

# 総合分析を実行
python scripts/ai_agent.py

# 仮想環境を終了
deactivate
```

## ファイル構成

```
yokohama-mayor-election-ai-analysis/
├── scripts/                         # 分析スクリプト
│   ├── subtitle_analyzer.py         # 字幕分析スクリプト
│   ├── ai_agent.py                  # 総合分析AIエージェント
│   ├── policy_analyzer.py           # 政策分析スクリプト
│   ├── youtube_comment_analyzer.py  # YouTubeコメント分析スクリプト
│   ├── youtube_comment_extractor.py # YouTubeコメント抽出スクリプト
│   └── subtitle_extraction.py       # 字幕抽出スクリプト
├── data/                            # データディレクトリ
│   ├── candidates/                  # 候補者政策ファイル
│   ├── comments/                    # YouTubeコメントデータ
│   ├── subtitles/                   # 抽出された字幕ファイル
│   └── conclusion/                  # 個別分析結果
│       ├── atsushi_fukuyama/        # 福山敦士の分析結果
│       ├── masatake_koyama/         # 小山正武の分析結果
│       ├── naoaki_saito/            # 齋藤直明の分析結果
│       ├── norimi_takahashi/        # 髙橋徳美の分析結果
│       ├── takeharu_yamanaka/       # 山中竹春の分析結果
│       └── yasuo_tanaka/            # 田中康夫の分析結果
├── analyzed/                        # 分析結果出力
│   ├── candidates_policy/           # 政策分析結果
│   ├── comments/                    # コメント分析結果
│   ├── subtitles/                   # 字幕分析結果
│   └── conclusion_report/           # 総合分析レポート
├── test/                            # テスト用データ
├── yokohama-election-env/           # 仮想環境
├── requirements.txt                 # 必要なライブラリ
├── setup_env.sh                     # 環境セットアップスクリプト
├── run_analysis.sh                  # 分析実行スクリプト
├── .env                             # 環境変数（OpenAI APIキー）
└── .gitignore                       # Git除外設定
```

## 分析対象候補者

### 山中竹春
- YouTube動画: https://www.youtube.com/watch?v=RMjozCHSiaI

### 髙橋徳美
- YouTube動画: https://www.youtube.com/watch?v=j3BJ2fI8TCc

### 田中康夫
- YouTube動画: https://www.youtube.com/watch?v=ZLEVe2ItDM0

### 小山正武
- YouTube動画: https://www.youtube.com/watch?v=v-RM-i6fpzQ&t=2s

### 齋藤直明
- YouTube動画: https://www.youtube.com/watch?v=C_lRZ4eCD30&t=1s

### 福山敦士
- YouTube動画: https://www.youtube.com/watch?v=KHbAYjNQHYQ&t=35s

## 分析内容

### 1. 字幕分析（subtitle_analyzer.py）
- YouTube演説動画の字幕内容を分析
- 演説の構成、論理、訴求力などを評価
- 政治素人でも理解できる分析結果を提供

### 2. コメント分析（comment_analyzer.py）
- YouTube動画のコメント欄を分析
- 有権者の反応や意見を集約
- 支持・反対の傾向を分析

### 3. 政策分析（policy_analyzer.py）
- 候補者の政策内容を分析
- 政策の具体性と実現可能性を評価
- 他候補との違いを明確化

### 4. 総合分析（ai_agent.py）
- 上記3つの分析結果を統合
- 有権者向けの投票参考レポートを生成
- 客観的で公平な総合評価を提供

## 必要なライブラリ

- youtube-transcript-api==1.1.1
- yt-dlp==2025.6.30
- openai==0.28.1
- python-dotenv==1.0.0
- requests==2.31.0

## 処理フロー

1. **データ収集**: YouTube動画から字幕とコメントを抽出
2. **個別分析**: 字幕、コメント、政策を個別に分析
3. **総合分析**: 3つの分析結果を統合して総合レポートを生成
4. **結果保存**: 分析結果を適切なディレクトリに保存

## 出力ファイル

### 個別分析結果
- `analyzed/subtitles/analysis_*.txt` - 字幕分析結果
- `analyzed/comments/comment_analysis_*.txt` - コメント分析結果
- `analyzed/candidates_policy/policy_analysis_*.txt` - 政策分析結果

### 総合分析結果
- `analyzed/conclusion_report/comprehensive_report_*.txt` - 有権者向け総合レポート

## 注意事項

- OpenAI APIキーが必要です（.envファイルに設定）
- インターネット接続が必要です
- 字幕が利用可能な動画のみ対応しています
- 分析結果は客観的で公平な立場から作成されます
- 機密情報（APIキーなど）は.gitignoreで除外されています

## ライセンス

このプロジェクトは教育・研究目的で作成されています。