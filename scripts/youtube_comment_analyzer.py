#!/usr/bin/env python3
"""
YouTubeコメント分析スクリプト
YouTubeコメント抽出ファイルをGPT APIで分析し、コメントの傾向を箇条書きで出力します。
"""

import openai
import os
import json
from datetime import datetime
from typing import Optional
import sys
from dotenv import load_dotenv

class YouTubeCommentAnalyzer:
    def __init__(self, api_key: Optional[str] = None):
        """
        YouTubeコメント分析器の初期化
        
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
    
    def read_comment_file(self, file_path: str) -> str:
        """
        コメントファイルの内容を読み込み
        
        Args:
            file_path: コメントファイルパス
            
        Returns:
            コメントファイルの内容
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            return content
        except FileNotFoundError:
            raise FileNotFoundError(f"ファイルが見つかりません: {file_path}")
        except Exception as e:
            raise Exception(f"ファイルの読み込みに失敗しました: {e}")
    
    def create_analysis_prompt(self, content: str, prompt_template: str, video_id: str = "", video_title: str = "") -> str:
        """
        分析用のプロンプトを作成
        
        Args:
            content: 分析対象のコメント内容
            prompt_template: プロンプトテンプレート
            video_id: 動画ID
            video_title: 動画タイトル
            
        Returns:
            完成したプロンプト
        """
        # 動画情報を追加
        video_info = ""
        if video_id:
            video_info = f"\n対象動画ID: {video_id}"
        if video_title:
            video_info += f"\n動画タイトル: {video_title}"
        
        return f"""{prompt_template}

以下が分析対象のYouTubeコメントです：{video_info}

{content}

分析結果は箇条書きで出力してください。"""
    
    def analyze_with_gpt(self, content: str, prompt_template: str, video_id: str = "", video_title: str = "", model: str = "gpt-4") -> str:
        """
        GPT APIを使用してコメントを分析
        
        Args:
            content: 分析対象のコメント内容
            prompt_template: プロンプトテンプレート
            video_id: 動画ID
            video_title: 動画タイトル
            model: 使用するGPTモデル
            
        Returns:
            分析結果
        """
        try:
            # プロンプトを作成
            prompt = self.create_analysis_prompt(content, prompt_template, video_id, video_title)
            
            # トークン数を概算
            estimated_tokens = len(prompt) // 4
            print(f"📊 推定トークン数: {estimated_tokens}")
            
            # GPT APIにリクエスト
            response = openai.ChatCompletion.create(
                model=model,
                messages=[
                    {"role": "system", "content": "あなたはYouTubeコメント分析の専門家です。コメントの傾向、感情、主要な話題、意見の分布などを客観的に分析し、詳細な洞察を箇条書きで提供してください。"},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=2000,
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
        analyzed_dir = os.path.join(base_dir, "analyzed", "comments")
        if not os.path.exists(analyzed_dir):
            os.makedirs(analyzed_dir)
            print(f"📁 分析結果保存ディレクトリを作成しました: {analyzed_dir}")
        
        # analyzed/commentsディレクトリに保存
        output_path = os.path.join(analyzed_dir, output_file)
        
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write("# YouTubeコメント分析結果\n")
            f.write(f"# 分析日時: {timestamp}\n")
            f.write(f"# 対象ファイル: {original_file}\n")
            f.write(f"# 使用プロンプト: {prompt_template}\n")
            f.write("=" * 50 + "\n\n")
            f.write(result)
        
        print(f"分析結果を保存しました: {output_path}")
    
    def analyze_comments(self, file_path: str, prompt_template: str, output_file: Optional[str] = None, model: str = "gpt-4"):
        """
        コメントファイルを分析して結果を保存
        
        Args:
            file_path: 分析対象のコメントファイルパス
            prompt_template: 分析用のプロンプトテンプレート
            output_file: 出力ファイルパス（Noneの場合は自動生成）
            model: 使用するGPTモデル
        """
        print(f"対象ファイル: {file_path}")
        print(f"使用モデル: {model}")
        print(f"プロンプト: {prompt_template}")
        print("-" * 50)
        
        try:
            # コメントファイル内容を読み込み
            print("コメントファイルを読み込み中...")
            content = self.read_comment_file(file_path)
            print(f"ファイルサイズ: {len(content)} 文字")
            
            # ファイル名から動画IDを抽出
            filename = os.path.basename(file_path)
            video_id = ""
            for known_id in ["RMjozCHSiaI", "KHbAYjNQHYQ", "v-RM-i6fpzQ", "C_lRZ4eCD30", "zi2cG3t8Xyc", "ZLEVe2ItDM0"]:
                if known_id in filename:
                    video_id = known_id
                    break
            
            # GPTで分析
            print("GPT APIでコメント分析中...")
            result = self.analyze_with_gpt(content, prompt_template, video_id, "", model)
            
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
                output_file = f"comment_analysis_{base_name}_{timestamp}.txt"
            
            self.save_analysis_result(result, output_file, file_path, prompt_template)
            
        except Exception as e:
            print(f"エラーが発生しました: {e}")
            sys.exit(1)

def main():
    # ここで分析対象のコメントファイルを指定してください
    target_file = "../data/comments/ZLEVe2ItDM0_20250802_raw.json"
    
    # 分析用のプロンプトを指定してください
    analysis_prompt = """あなたは分析の専門家です。YouTubeのコメントを見て傾向を分析してください。

以下の観点から分析を行ってください：
• コメントの全体的な感情傾向（賛成・反対・中立）
• 主要な話題やキーワード
• 意見の分布と特徴
• いいね数の傾向
• 投稿者の属性や特徴
• 議論の焦点となっている問題
• コメントの質や内容レベル
• 政策や公約に関する言及

分析は客観的で公平な立場から行い、データに基づいた洞察を提供してください。
各観点は2,3行でまとめ、箇条書きで出力してください。
分析結果は政治素人でも理解できるように作成してください。
どの候補者に対するコメントか明記してください
"""
    
    # 設定を変更したい場合は、以下の値を変更してください
    output_file = None  # 出力ファイル名（Noneの場合は自動生成）
    gpt_model = "gpt-4-turbo"  # 使用するGPTモデル
    
    print("YouTubeコメント分析を開始します...")
    print(f"対象ファイル: {target_file}")
    print(f"使用モデル: {gpt_model}")
    print("-" * 50)
    
    try:
        # 分析器を初期化
        analyzer = YouTubeCommentAnalyzer()
        
        # コメントを分析
        analyzer.analyze_comments(target_file, analysis_prompt, output_file, gpt_model)
        
        print("\n分析が完了しました！")
        
    except Exception as e:
        print(f"エラーが発生しました: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main() 