#!/usr/bin/env python3
"""
GPT APIを使用したYoutube字幕内容を要約するスクリプト
指定されたファイルの内容をGPT APIで分析・要約し、箇条書きで出力します。
"""

import openai
import os
import json
from datetime import datetime
from typing import Optional
import sys
from dotenv import load_dotenv

class SubtitleAnalyzer:
    def __init__(self, api_key: Optional[str] = None):
        """
        字幕分析器の初期化
        
        Args:
            api_key: OpenAI APIキー（Noneの場合は環境変数から取得）
        """
        # 環境変数を読み込み
        load_dotenv()
        
        if api_key:
            openai.api_key = api_key
        else:
            # OpenAIのAPIキーを環境変数から読み込み
            api_key = os.getenv("OPENAI_API_KEY")
            if not api_key:
                print("❌ OPENAI_API_KEYが設定されていません")
                print("   .envファイルにOPENAI_API_KEY=your_api_keyを設定してください")
                raise ValueError("OpenAI APIキーが設定されていません。.envファイルにOPENAI_API_KEY=your_api_keyを設定してください。")
            
            openai.api_key = api_key
            print(f"✅ APIキーが読み込まれました: {api_key[:20]}...")
    
    def read_file_content(self, file_path: str) -> str:
        """
        ファイルの内容を読み込み
        
        Args:
            file_path: ファイルパス
            
        Returns:
            ファイルの内容
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            return content
        except FileNotFoundError:
            raise FileNotFoundError(f"ファイルが見つかりません: {file_path}")
        except Exception as e:
            raise Exception(f"ファイルの読み込みに失敗しました: {e}")
    
    def create_analysis_prompt(self, content: str, prompt_template: str) -> str:
        """
        分析用のプロンプトを作成
        
        Args:
            content: 分析対象の内容
            prompt_template: プロンプトテンプレート
            
        Returns:
            完成したプロンプト
        """
        return f"""{prompt_template}

以下が分析対象の内容です：

{content}

分析結果は箇条書きで出力してください。"""
    
    def analyze_subtitle_with_gpt(self, content: str, prompt_template: str, model: str = "gpt-4") -> str:
        """
        GPT APIを使用して字幕内容を分析
        
        Args:
            content: 分析対象の字幕内容
            prompt_template: プロンプトテンプレート
            model: 使用するGPTモデル
            
        Returns:
            分析結果
        """
        try:
            # プロンプトを作成
            prompt = self.create_analysis_prompt(content, prompt_template)
            
            # トークン数を概算
            estimated_tokens = len(prompt) // 4
            print(f"📊 推定トークン数: {estimated_tokens}")
            
            # GPT APIにリクエスト
            response = openai.ChatCompletion.create(
                model=model,
                messages=[
                    {"role": "system", "content": "あなたは専門的な分析を行うAIアシスタントです。指定されたプロンプトに従って、客観的で詳細な分析を箇条書きで提供してください。"},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=4000,
                temperature=0.3
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            raise Exception(f"GPT APIでの分析に失敗しました: {e}")
    
    def save_analysis_result(self, result: str, output_file: str, original_file: str, prompt_template: str):
        """
        分析結果をファイルに保存
        
        Args:
            result: 分析結果
            output_file: 出力ファイルパス
            original_file: 元のファイルパス
            prompt_template: 使用したプロンプトテンプレート
        """
        # analyzedディレクトリを作成（スクリプトの場所基準で絶対パスを組み立て）
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        analyzed_dir = os.path.join(base_dir, "analyzed", "subtitles")
        if not os.path.exists(analyzed_dir):
            os.makedirs(analyzed_dir)
            print(f"📁 分析結果保存ディレクトリを作成しました: {analyzed_dir}")
        
        # analyzed/subtitlesディレクトリに保存
        output_path = os.path.join(analyzed_dir, output_file)
        
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write("# GPT分析結果\n")
            f.write(f"# 分析日時: {timestamp}\n")
            f.write(f"# 対象ファイル: {original_file}\n")
            f.write(f"# 使用プロンプト: {prompt_template}\n")
            f.write("=" * 50 + "\n\n")
            f.write(result)
        
        print(f"分析結果を保存しました: {output_path}")
    
    def analyze_subtitle_file(self, file_path: str, prompt_template: str, output_file: Optional[str] = None, model: str = "gpt-4"):
        """
        字幕ファイルを分析して結果を保存
        
        Args:
            file_path: 分析対象の字幕ファイルパス
            prompt_template: 分析用のプロンプトテンプレート
            output_file: 出力ファイルパス（Noneの場合は自動生成）
            model: 使用するGPTモデル
        """
        print(f"対象ファイル: {file_path}")
        print(f"使用モデル: {model}")
        print(f"プロンプト: {prompt_template}")
        print("-" * 50)
        
        try:
            # ファイル内容を読み込み
            print("ファイルを読み込み中...")
            content = self.read_file_content(file_path)
            print(f"ファイルサイズ: {len(content)} 文字")
            
            # GPTで分析
            print("GPT APIで分析中...")
            result = self.analyze_subtitle_with_gpt(content, prompt_template, model)
            
            # 結果を表示
            print("\n" + "=" * 50)
            print("分析結果:")
            print("=" * 50)
            print(result)
            print("=" * 50)
            
            # 結果をファイルに保存
            if output_file is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                base_name = os.path.splitext(os.path.basename(file_path))[0]
                output_file = f"analysis_{base_name}_{timestamp}.txt"
            
            # analyzedディレクトリに保存
            self.save_analysis_result(result, output_file, file_path, prompt_template)
            
        except Exception as e:
            print(f"エラーが発生しました: {e}")
            sys.exit(1)

def main():
    # ここで分析対象のファイルを指定してください
    target_file = "../data/subtitles/ZLEVe2ItDM0_20250730_cleaned.txt"
    
    # 分析用のプロンプトを指定してください
    analysis_prompt = """あなたは政治の専門家であり、中立な立場から次の市長候補の演説を分析してください。

以下の観点から分析を行ってください：
• 主要な政策提案
• 演説の構成と論理
• 具体的な数値や根拠の提示
• 聴衆への訴求力
• 他候補との違い
• 実現可能性
• 課題や懸念点

分析は客観的で公平な立場から行い、事実に基づいた評価を提供してください。
分析結果は政治素人でも理解できるように作成してください。
誰の演説かを明記してください。

【重要】出力形式について：
- 各分析結果は2,3行でまとめてくださし
- 文章の末尾（。の後）には改行を入れてください
"""
    
    # 設定を変更したい場合は、以下の値を変更してください
    output_file = None  # 出力ファイル名（Noneの場合は自動生成）
    gpt_model = "gpt-4-turbo"
    print("GPT APIを使用した字幕分析を開始します...")
    print(f"対象ファイル: {target_file}")
    print(f"使用モデル: {gpt_model}")
    print("-" * 50)
    
    try:
        # 字幕分析器を初期化
        analyzer = SubtitleAnalyzer()
        
        # 字幕ファイルを分析
        analyzer.analyze_subtitle_file(target_file, analysis_prompt, output_file, gpt_model)
        
        print("\n分析が完了しました！")
        
    except Exception as e:
        print(f"エラーが発生しました: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main() 