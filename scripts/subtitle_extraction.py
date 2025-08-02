from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api.formatters import TextFormatter
from youtube_transcript_api._errors import TranscriptsDisabled, NoTranscriptFound, VideoUnavailable
import os
from datetime import datetime
import requests
import json
import re

def subtitle_cleaner(text: str) -> str:
    """
    字幕テキストを自然な文章に整形する
    - 文の途中の改行をスペースに変換
    - 句点（。！？）の後の改行は残す
    - 重複語や不自然な区切りも調整可能
    """
    # 改行を仮のマーカーに変換
    text = text.replace('\n', '<BR>')

    # 句点・感嘆符・疑問符の後には改行を残す
    text = re.sub(r'([。！？])<BR>', r'\1\n', text)

    # それ以外の <BR> はスペースに置換（文の途中）
    text = text.replace('<BR>', ' ')

    # 句読点の前にスペースが入ってしまった場合の調整
    text = re.sub(r'\s+([、。！？])', r'\1', text)

    # 不要な連続スペースを削除
    text = re.sub(r'\s{2,}', ' ', text)

    return text.strip()

def get_video_info(video_id):
    """YouTube動画の情報を取得"""
    try:
        # YouTube Data API v3を使用して動画情報を取得
        url = f"https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v={video_id}&format=json"
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        return {
            'title': data.get('title', 'Unknown Title'),
            'author': data.get('author_name', 'Unknown Author'),
            'url': f"https://www.youtube.com/watch?v={video_id}"
        }
    except Exception as e:
        print(f"⚠️ 動画情報の取得に失敗: {e}")
        return {
            'title': 'Unknown Title',
            'author': 'Unknown Author',
            'url': f"https://www.youtube.com/watch?v={video_id}"
        }

def save_subtitles_to_file(video_id, raw_text, cleaned_text):
    """字幕テキストをファイルに保存"""
    # 動画情報を取得
    video_info = get_video_info(video_id)
    
    # 出力ディレクトリを作成（スクリプトの場所基準で絶対パスを組み立て）
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    output_dir = os.path.join(base_dir, "data/subtitles")
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    # タイムスタンプを生成（日付のみ）
    timestamp = datetime.now().strftime("%Y%m%d")
    
    # 整形後の字幕ファイル
    cleaned_filename = f"{video_id}_{timestamp}_cleaned.txt"
    cleaned_filepath = os.path.join(output_dir, cleaned_filename)
    
    # 整形後の字幕を保存
    with open(cleaned_filepath, 'w', encoding='utf-8') as f:
        f.write(f"# YouTube字幕抽出結果（整形後）\n")
        f.write(f"# 動画タイトル: {video_info['title']}\n")
        f.write(f"# チャンネル: {video_info['author']}\n")
        f.write(f"# 動画URL: {video_info['url']}\n")
        f.write(f"# 動画ID: {video_id}\n")
        f.write(f"# 抽出日時: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"# 文字数: {len(cleaned_text)}\n")
        f.write(f"{'='*50}\n\n")
        f.write(cleaned_text)
    
    print(f"💾 整形後の字幕を保存しました: {cleaned_filepath}")
    print(f"📺 動画タイトル: {video_info['title']}")
    print(f"👤 チャンネル: {video_info['author']}")
    
    return cleaned_filepath

def get_subtitles(video_url_or_id):
    # URLから動画IDを抽出（シンプルな方法）
    if "v=" in video_url_or_id:
        video_id = video_url_or_id.split("v=")[-1].split("&")[0]
    else:
        video_id = video_url_or_id  # 直接IDが渡された場合

    try:
        # 日本語字幕を優先的に取得
        transcript_list = YouTubeTranscriptApi.list_transcripts(video_id)
        transcript = transcript_list.find_transcript(['ja', 'ja-Hans', 'ja-Hant'])
    except NoTranscriptFound:
        print("❌ 字幕が見つかりませんでした。")
        return
    except TranscriptsDisabled:
        print("❌ この動画は字幕が無効化されています。")
        return
    except VideoUnavailable:
        print("❌ 動画が存在しないか、非公開です。")
        return
    except Exception as e:
        print(f"❌ 予期しないエラー: {e}")
        return

    # 字幕をテキストとして整形
    formatter = TextFormatter()
    raw_text = formatter.format_transcript(transcript.fetch())

    # 字幕を自然な文章に整形
    cleaned_text = subtitle_cleaner(raw_text)

    print("\n✅ 字幕取得成功：\n")
    print("【元の字幕】")
    print(raw_text)
    print("\n" + "="*50 + "\n")
    print("【整形後の字幕】")
    print(cleaned_text)
    
    # ファイルに保存
    save_subtitles_to_file(video_id, raw_text, cleaned_text)

if __name__ == "__main__":
    # ここにYouTubeの動画URLまたはIDを入れてください
    video = "https://www.youtube.com/watch?v=KHbAYjNQHYQ&t=35s"
    get_subtitles(video)
