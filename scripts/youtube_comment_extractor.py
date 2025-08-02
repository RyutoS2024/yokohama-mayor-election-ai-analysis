#!/usr/bin/env python3
"""
YouTube動画コメント抽出スクリプト
指定されたYouTube動画のコメント欄からコメントを取得し、整形して保存します。
"""

import yt_dlp
import json
import os
import re
from datetime import datetime
from typing import List, Dict, Any, Optional
import sys

class YouTubeCommentExtractor:
    def __init__(self, output_dir: str = None):
        """
        YouTubeコメント抽出器の初期化
        
        Args:
            output_dir: コメント保存先ディレクトリ
        """
        if output_dir is None:
            # このスクリプトファイルの親ディレクトリ（yokohama-mayor-election-ai-analysis）を基準にする
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            output_dir = os.path.join(base_dir, "data/comments")
        self.output_dir = output_dir
        self.ensure_output_dir()
        
    def ensure_output_dir(self):
        """出力ディレクトリが存在しない場合は作成"""
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
            
    def extract_video_id(self, url: str) -> str:
        """
        YouTube URLから動画IDを抽出
        
        Args:
            url: YouTube動画URL
            
        Returns:
            動画ID
        """
        # 様々なYouTube URL形式に対応
        patterns = [
            r'(?:youtube\.com\/watch\?v=|youtu\.be\/|youtube\.com\/embed\/)([^&\n?#]+)',
            r'youtube\.com\/watch\?.*v=([^&\n?#]+)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        
        raise ValueError(f"Invalid YouTube URL: {url}")
    
    def get_video_info(self, video_id: str) -> Dict[str, Any]:
        """
        動画の基本情報を取得
        
        Args:
            video_id: 動画ID
            
        Returns:
            動画情報の辞書
        """
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
            'extract_flat': False,
        }
        
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(f"https://www.youtube.com/watch?v={video_id}", download=False)
                return {
                    'title': info.get('title', 'Unknown Title'),
                    'channel': info.get('uploader', 'Unknown Channel'),
                    'upload_date': info.get('upload_date', 'Unknown Date'),
                    'duration': info.get('duration', 0),
                    'view_count': info.get('view_count', 0),
                    'like_count': info.get('like_count', 0),
                    'comment_count': info.get('comment_count', 0)
                }
        except Exception as e:
            print(f"動画情報の取得に失敗しました: {e}")
            return {
                'title': 'Unknown Title',
                'channel': 'Unknown Channel',
                'upload_date': 'Unknown Date',
                'duration': 0,
                'view_count': 0,
                'like_count': 0,
                'comment_count': 0
            }
    
    def extract_comments(self, video_id: str, max_comments: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        動画のコメントを抽出
        
        Args:
            video_id: 動画ID
            max_comments: 取得するコメントの最大数（Noneの場合は全て取得）
            
        Returns:
            コメントのリスト
        """
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
            'extract_flat': False,
            'writecomments': True,
            'getcomments': True,
        }
        
        comments = []
        
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(f"https://www.youtube.com/watch?v={video_id}", download=False)
                
                if 'comments' in info and info['comments']:
                    for comment in info['comments']:
                        if max_comments and len(comments) >= max_comments:
                            break
                            
                        comment_data = {
                            'text': comment.get('text', ''),
                            'like_count': comment.get('like_count', 0)
                        }
                        comments.append(comment_data)
                        
                        # 返信コメントも取得
                        if 'replies' in comment and comment['replies']:
                            for reply in comment['replies']:
                                if max_comments and len(comments) >= max_comments:
                                    break
                                    
                                reply_data = {
                                    'text': reply.get('text', ''),
                                    'like_count': reply.get('like_count', 0),
                                    'is_reply': True
                                }
                                comments.append(reply_data)
                                
        except Exception as e:
            print(f"コメントの取得に失敗しました: {e}")
            
        return comments
    
    def save_comments_raw(self, video_id: str, comments: List[Dict[str, Any]], video_info: Dict[str, Any]):
        """
        コメントを生データとして保存
        
        Args:
            video_id: 動画ID
            comments: コメントリスト
            video_info: 動画情報
        """
        timestamp = datetime.now().strftime("%Y%m%d")
        filename = f"{video_id}_{timestamp}_raw.json"
        filepath = os.path.join(self.output_dir, filename)
        
        data = {
            'video_info': video_info,
            'extraction_info': {
                'timestamp': timestamp,
                'total_comments': len(comments),
                'video_id': video_id
            },
            'comments': comments
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            
        print(f"生データを保存しました: {filepath}")
    
    def save_comments_cleaned(self, video_id: str, comments: List[Dict[str, Any]], video_info: Dict[str, Any]):
        """
        コメントを見やすい形式で保存
        
        Args:
            video_id: 動画ID
            comments: コメントリスト
            video_info: 動画情報
        """
        timestamp = datetime.now().strftime("%Y%m%d")
        filename = f"{video_id}_{timestamp}_cleaned.txt"
        filepath = os.path.join(self.output_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            # ヘッダー情報
            f.write("# YouTubeコメント抽出結果（整形後）\n")
            f.write(f"# 動画タイトル: {video_info['title']}\n")
            f.write(f"# チャンネル: {video_info['channel']}\n")
            f.write(f"# 動画URL: https://www.youtube.com/watch?v={video_id}\n")
            f.write(f"# 動画ID: {video_id}\n")
            f.write(f"# 抽出日時: {timestamp}\n")
            f.write(f"# コメント数: {len(comments)}\n")
            f.write("=" * 50 + "\n\n")
            
            # コメントをそのままの順序で保存
            sorted_comments = comments
            
            for i, comment in enumerate(sorted_comments, 1):
                f.write(f"【コメント {i}】\n")
                f.write(f"いいね数: {comment['like_count']}\n")
                
                if comment.get('is_reply'):
                    f.write(f"返信コメント\n")
                
                f.write(f"内容:\n{comment['text']}\n")
                f.write("-" * 30 + "\n\n")
                
        print(f"整形データを保存しました: {filepath}")
    
    def extract_and_save(self, url: str, max_comments: Optional[int] = None, save_both: bool = True):
        """
        コメントを抽出して保存
        
        Args:
            url: YouTube動画URL
            max_comments: 取得するコメントの最大数
            save_both: 生データと整形データの両方を保存するか
        """
        try:
            # 動画IDを抽出
            video_id = self.extract_video_id(url)
            print(f"動画ID: {video_id}")
            
            # 動画情報を取得
            print("動画情報を取得中...")
            video_info = self.get_video_info(video_id)
            print(f"タイトル: {video_info['title']}")
            print(f"チャンネル: {video_info['channel']}")
            print(f"コメント数: {video_info['comment_count']}")
            
            # コメントを取得
            print("コメントを取得中...")
            comments = self.extract_comments(video_id, max_comments)
            print(f"取得したコメント数: {len(comments)}")
            
            if not comments:
                print("コメントが見つかりませんでした。")
                return
            
            # 保存
            if save_both:
                self.save_comments_raw(video_id, comments, video_info)
                self.save_comments_cleaned(video_id, comments, video_info)
            else:
                self.save_comments_cleaned(video_id, comments, video_info)
                
            print("コメントの抽出と保存が完了しました！")
            
        except Exception as e:
            print(f"エラーが発生しました: {e}")
            sys.exit(1)

def main():
    # ここでYouTube動画のURLを指定してください
    youtube_url = "https://www.youtube.com/watch?v=ZLEVe2ItDM0"
    
    # 設定を変更したい場合は、以下の値を変更してください
    max_comments = None  # 取得するコメントの最大数（Noneの場合は全て取得）
    save_both = True  # True: 生データと整形データの両方保存, False: 整形データのみ
    
    print(f"対象URL: {youtube_url}")
    print(f"最大コメント数: {max_comments if max_comments else '制限なし'}")
    print(f"保存形式: {'両方' if save_both else '整形データのみ'}")
    print("-" * 50)
    
    extractor = YouTubeCommentExtractor()  # 引数なしで必ず正しい場所に保存
    extractor.extract_and_save(youtube_url, max_comments, save_both)

if __name__ == "__main__":
    main() 