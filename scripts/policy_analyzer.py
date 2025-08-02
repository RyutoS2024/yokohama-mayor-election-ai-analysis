#!/usr/bin/env python3
"""
候補者政策分析スクリプト
選挙ドットコムから取得した候補者の政策を分析し、詳細な洞察を提供します。
"""

import openai
import os
import json
from datetime import datetime
from typing import Optional, Dict, List, Any
import sys
from dotenv import load_dotenv

class PolicyAnalyzer:
    def __init__(self, api_key: Optional[str] = None):
        """
        政策分析器の初期化
        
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
    
    def read_policy_file(self, file_path: str) -> str:
        """
        政策ファイルの内容を読み込み
        
        Args:
            file_path: 政策ファイルパス
            
        Returns:
            政策ファイルの内容
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            return content
        except FileNotFoundError:
            raise FileNotFoundError(f"ファイルが見つかりません: {file_path}")
        except Exception as e:
            raise Exception(f"ファイルの読み込みに失敗しました: {e}")
    
    def create_analysis_prompt(self, candidate_name: str, policy_content: str) -> str:
        """
        分析用のプロンプトを作成
        
        Args:
            candidate_name: 候補者名
            policy_content: 政策内容
            
        Returns:
            完成したプロンプト
        """
        return f"""あなたは政治の専門家です。{candidate_name}候補の政策を詳細に分析してください。

以下が{candidate_name}候補の政策内容です：

{policy_content}

以下の観点から詳細な分析を行ってください：

## 1. 政策の方向性
• 全体的な政策の方向性と特徴
• 他の候補者との違い
• 政策の一貫性

## 2. 重点政策
• 最も重視している政策分野
• 優先順位の高い政策
• 独自性のある政策

## 3. 候補者の思考
• 政策決定の背景にある考え方
• 問題認識の特徴
• 解決アプローチの傾向

## 4. 候補者が重点とすること
• 最も力を入れたい分野
• 実現したい横浜市の姿
• 政策の根底にある価値観

## 5. 4年後の横浜市の姿
• 掲げる政策を達成すると4年後どのような横浜市になっていると考えられるか
• 具体的な変化の予想
• 市民生活への影響

## 6. 実現可能性
• 政策の実現可能性の評価
• 必要な財源やリソース
• 実現に向けた課題

## 7. 市民のメリット/デメリット
• 政策が実現することで得られる市民のメリット
• 考えられるデメリットや副作用
• 市民生活への具体的な影響

## 8. 政策のターゲット層
• 主なターゲットとなる市民層
• 恩恵を受ける人々
• 影響を受ける業界や団体

## 9. どんな人に向いた政策か
• この政策が特に魅力的な人々
• 支持しやすい有権者の特徴
• 政策の訴求力

## 10. 総合評価
• 政策全体の評価
• 強みと弱み
• 改善点や提案

分析は客観的で公平な立場から行い、事実に基づいた詳細な洞察を提供してください。各項目について具体的な例や根拠を示しながら分析してください。
分析結果は政治素人でも理解できるように作成してください。

【重要】出力形式について：
- 各分析結果は2,3行でまとめてくださし
- 文章の末尾（。の後）には改行を入れてください
"""
    
    def analyze_with_gpt(self, candidate_name: str, policy_content: str, model: str = "gpt-4") -> str:
        """
        GPT APIを使用して政策を分析
        
        Args:
            candidate_name: 候補者名
            policy_content: 政策内容
            model: 使用するGPTモデル
            
        Returns:
            分析結果
        """
        try:
            # プロンプトを作成
            prompt = self.create_analysis_prompt(candidate_name, policy_content)
            
            # トークン数を概算
            estimated_tokens = len(prompt) // 4
            print(f"📊 推定トークン数: {estimated_tokens}")
            
            # GPT APIにリクエスト
            response = openai.ChatCompletion.create(
                model=model,
                messages=[
                    {"role": "system", "content": "あなたは政治分析の専門家です。選挙候補者の政策を客観的で詳細に分析し、具体的な洞察を提供してください。"},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=4000,
                temperature=0.3
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            raise Exception(f"GPT APIでの分析に失敗しました: {e}")
    
    def save_analysis_result(self, result: str, output_file: str, candidate_name: str, policy_file: str):
        """
        分析結果をファイルに保存
        
        Args:
            result: 分析結果
            output_file: 出力ファイルパス
            candidate_name: 候補者名
            policy_file: 元の政策ファイルパス
        """
        # analyzedディレクトリを作成（親ディレクトリのanalyzedフォルダに保存）
        analyzed_dir = "../analyzed/candidates_policy"
        if not os.path.exists(analyzed_dir):
            os.makedirs(analyzed_dir)
            print(f"📁 分析結果保存ディレクトリを作成しました: {analyzed_dir}")
        
        # analyzedディレクトリに保存
        output_path = os.path.join(analyzed_dir, output_file)
        
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write("# 候補者政策分析結果\n")
            f.write(f"# 分析日時: {timestamp}\n")
            f.write(f"# 候補者: {candidate_name}\n")
            f.write(f"# 政策ファイル: {policy_file}\n")
            f.write("=" * 60 + "\n\n")
            f.write(result)
        
        print(f"分析結果を保存しました: {output_path}")
    
    def analyze_policy(self, policy_file: str, candidate_name: str, output_file: Optional[str] = None, model: str = "gpt-4"):
        """
        政策ファイルを分析して結果を保存
        
        Args:
            policy_file: 分析対象の政策ファイルパス
            candidate_name: 候補者名
            output_file: 出力ファイルパス（Noneの場合は自動生成）
            model: 使用するGPTモデル
        """
        print(f"候補者: {candidate_name}")
        print(f"政策ファイル: {policy_file}")
        print(f"使用モデル: {model}")
        print("-" * 50)
        
        try:
            # 政策ファイル内容を読み込み
            print("政策ファイルを読み込み中...")
            policy_content = self.read_policy_file(policy_file)
            print(f"ファイルサイズ: {len(policy_content)} 文字")
            
            # GPTで分析
            print("GPT APIで政策分析中...")
            result = self.analyze_with_gpt(candidate_name, policy_content, model)
            
            # 結果を表示
            print("\n" + "=" * 60)
            print("分析結果:")
            print("=" * 60)
            print(result)
            print("=" * 60)
            
            # 結果をファイルに保存
            if output_file is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                output_file = f"policy_analysis_{candidate_name}_{timestamp}.txt"
            
            self.save_analysis_result(result, output_file, candidate_name, policy_file)
            
        except Exception as e:
            print(f"エラーが発生しました: {e}")
            sys.exit(1)

def main():
    # ここで分析対象の政策ファイルと候補者名を指定してください
    policy_file = "../data/candidates/yasuo_tanaka_policy.txt"
    candidate_name = "田中康夫"
    
    # 設定を変更したい場合は、以下の値を変更してください
    output_file = None  # 出力ファイル名（Noneの場合は自動生成）
    gpt_model = "gpt-4-turbo"  # 使用するGPTモデル
    
    print("候補者政策分析を開始します...")
    print(f"候補者: {candidate_name}")
    print(f"政策ファイル: {policy_file}")
    print(f"使用モデル: {gpt_model}")
    print("-" * 50)
    
    try:
        # 分析器を初期化
        analyzer = PolicyAnalyzer()
        
        # 政策を分析
        analyzer.analyze_policy(policy_file, candidate_name, output_file, gpt_model)
        
        print("\n分析が完了しました！")
        
    except Exception as e:
        print(f"エラーが発生しました: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main() 