#!/usr/bin/env python3
"""
AI Agent for Comprehensive Political Analysis
各分析結果（コメント分析、政策分析、字幕分析）を総合的に分析し、
有権者が投票に役立つレポートを作成するスクリプト
"""

import openai
import os
import json
from datetime import datetime
from typing import Optional, Dict, List
import sys
from dotenv import load_dotenv

class PoliticalAnalysisAgent:
    def __init__(self, api_key: Optional[str] = None):
        """
        政治分析AIエージェントの初期化
        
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
    
    def read_analysis_file(self, file_path: str) -> str:
        """
        分析ファイルの内容を読み込み
        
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
    
    def create_comprehensive_analysis_prompt(self, comment_analysis: str, policy_analysis: str, subtitle_analysis: str, candidate_name: str) -> str:
        """
        総合分析用のプロンプトを作成
        
        Args:
            comment_analysis: コメント分析結果
            policy_analysis: 政策分析結果
            subtitle_analysis: 字幕分析結果
            candidate_name: 候補者名
            
        Returns:
            完成したプロンプト
        """
        return f"""あなたは政治分析の専門家であり、有権者が投票判断をする際の参考となる総合レポートを作成してください。

候補者名: {candidate_name}

以下の3つの分析結果を総合的に分析し、有権者向けの投票参考レポートを作成してください：

【1. コメント分析結果】
{comment_analysis}

【2. 政策分析結果】
{policy_analysis}

【3. 字幕分析結果】
{subtitle_analysis}

【レポート作成の指示】
以下の構成で、有権者が理解しやすい総合レポートを作成してください：

## 候補者概要
- 候補者の基本情報と特徴
- 全体的な印象と評価

## 主要政策の評価
- 最も重要な政策提案
- 政策の具体性と実現可能性
- 他候補との違い

## 演説・コミュニケーション能力
- 演説の印象と効果
- 聴衆への訴求力
- コミュニケーションスタイル

## 有権者からの評価
- コメント欄での支持・反対の傾向
- 有権者が注目しているポイント
- 懸念や期待されている点

## 総合評価と投票への参考
- 強みと弱みのバランス
- 特定の有権者層への適合性
- 投票判断の参考ポイント

【重要】
- 客観的で公平な分析を行ってください
- 有権者が理解しやすい言葉で説明してください
- 具体的な根拠を示してください
- 中立な立場を保ってください
- 各セクションは2-3行でまとめてください
- 総合レポートには5つの観点のみ記述してください
"""
    
    def generate_comprehensive_report(self, comment_analysis: str, policy_analysis: str, subtitle_analysis: str, candidate_name: str, model: str = "gpt-4") -> str:
        """
        総合レポートを生成
        
        Args:
            comment_analysis: コメント分析結果
            policy_analysis: 政策分析結果
            subtitle_analysis: 字幕分析結果
            candidate_name: 候補者名
            model: 使用するGPTモデル
            
        Returns:
            総合レポート
        """
        try:
            # プロンプトを作成
            prompt = self.create_comprehensive_analysis_prompt(comment_analysis, policy_analysis, subtitle_analysis, candidate_name)
            
            # トークン数を概算
            estimated_tokens = len(prompt) // 4
            print(f"📊 推定トークン数: {estimated_tokens}")
            
            # GPT APIにリクエスト
            response = openai.ChatCompletion.create(
                model=model,
                messages=[
                    {"role": "system", "content": "あなたは政治分析の専門家であり、有権者が投票判断をする際の参考となる客観的で公平な総合レポートを作成するAIアシスタントです。"},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=4000,
                temperature=0.3
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            raise Exception(f"総合レポート生成に失敗しました: {e}")
    
    def save_comprehensive_report(self, report: str, candidate_name: str, output_file: Optional[str] = None):
        """
        総合レポートをファイルに保存
        
        Args:
            report: 総合レポート
            candidate_name: 候補者名
            output_file: 出力ファイルパス（Noneの場合は自動生成）
        """
        # analyzedディレクトリを作成
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        analyzed_dir = os.path.join(base_dir, "analyzed", "conclusion_report")
        if not os.path.exists(analyzed_dir):
            os.makedirs(analyzed_dir)
            print(f"📁 総合レポート保存ディレクトリを作成しました: {analyzed_dir}")
        
        # 出力ファイル名を決定
        if output_file is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = f"comprehensive_report_{candidate_name}_{timestamp}.txt"
        
        # analyzed/conclusion_reportディレクトリに保存
        output_path = os.path.join(analyzed_dir, output_file)
        
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write("# 有権者向け総合投票参考レポート\n")
            f.write(f"# 作成日時: {timestamp}\n")
            f.write(f"# 対象候補者: {candidate_name}\n")
            f.write("=" * 60 + "\n\n")
            f.write(report)
        
        print(f"総合レポートを保存しました: {output_path}")
    
    def analyze_candidate(self, candidate_name: str, comment_file: str, policy_file: str, subtitle_file: str, output_file: Optional[str] = None, model: str = "gpt-4"):
        """
        候補者の3つの分析結果を総合的に分析
        
        Args:
            candidate_name: 候補者名
            comment_file: コメント分析ファイルパス
            policy_file: 政策分析ファイルパス
            subtitle_file: 字幕分析ファイルパス
            output_file: 出力ファイルパス（Noneの場合は自動生成）
            model: 使用するGPTモデル
        """
        print(f"候補者: {candidate_name}")
        print(f"使用モデル: {model}")
        print("-" * 50)
        
        try:
            # 各分析ファイルを読み込み
            print("分析ファイルを読み込み中...")
            comment_analysis = self.read_analysis_file(comment_file)
            policy_analysis = self.read_analysis_file(policy_file)
            subtitle_analysis = self.read_analysis_file(subtitle_file)
            
            print(f"コメント分析ファイル: {len(comment_analysis)} 文字")
            print(f"政策分析ファイル: {len(policy_analysis)} 文字")
            print(f"字幕分析ファイル: {len(subtitle_analysis)} 文字")
            
            # 総合レポートを生成
            print("総合レポートを生成中...")
            report = self.generate_comprehensive_report(comment_analysis, policy_analysis, subtitle_analysis, candidate_name, model)
            
            # 結果を表示
            print("\n" + "=" * 60)
            print("総合投票参考レポート:")
            print("=" * 60)
            print(report)
            print("=" * 60)
            
            # 結果をファイルに保存
            self.save_comprehensive_report(report, candidate_name, output_file)
            
        except Exception as e:
            print(f"エラーが発生しました: {e}")
            sys.exit(1)

def main():
    # 分析対象の候補者とファイルを指定してください
    candidate_name = "田中康夫"
    
    # 各分析ファイルのパスを指定
    comment_file = "../data/conclusion/yasuo_tanaka/comment_analysis.txt"
    policy_file = "../data/conclusion/yasuo_tanaka/policy_analysis.txt"
    subtitle_file = "../data/conclusion/yasuo_tanaka/subtitle_analysis.txt"
    
    # 設定を変更したい場合は、以下の値を変更してください
    output_file = None  # 出力ファイル名（Noneの場合は自動生成）
    gpt_model = "gpt-4-turbo"
    
    print("AI Agentによる総合政治分析を開始します...")
    print(f"対象候補者: {candidate_name}")
    print(f"使用モデル: {gpt_model}")
    print("-" * 50)
    
    try:
        # AIエージェントを初期化
        agent = PoliticalAnalysisAgent()
        
        # 候補者を総合分析
        agent.analyze_candidate(candidate_name, comment_file, policy_file, subtitle_file, output_file, gpt_model)
        
        print("\n総合分析が完了しました！")
        
    except Exception as e:
        print(f"エラーが発生しました: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
