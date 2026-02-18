from googleapiclient.discovery import build
from datetime import datetime
import pandas as pd
import os
import isodate  

API_KEY = "AIzaSyCTuTEvSSkr1RMfg_ctdcevMxKxjqTn_5I"

#url = https://www.youtube.com/watch?v=ch4EsgfHOJc&t=147s
VIDEO_ID = "ch4EsgfHOJc"
FILE_NAME = "youtube_analysis_log.xlsx"

youtube = build('youtube', 'v3', developerKey=API_KEY)

def get_video_data():
    try:
        request = youtube.videos().list(
            part="snippet,statistics,contentDetails",
            id=VIDEO_ID
        )
        response = request.execute()

        if not response['items']:
            print("영상을 찾을 수 없습니다. ID를 확인해주세요.")
            return None

        item = response['items'][0]
        snippet = item['snippet']
        stats = item['statistics']
        content = item['contentDetails']

        # 1. 수집 시간
        collection_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        # 2. 업로드일 (지저분한 시간 떼고 날짜만: 2024-05-21)
        upload_date = snippet['publishedAt'].split('T')[0]

        # 3. 영상 길이 (ISO 포맷 -> 초 단위 변환. 예: 18분 55초 -> 1135)
        duration_iso = content['duration']
        duration_seconds = int(isodate.parse_duration(duration_iso).total_seconds())

        # 4. 태그 (리스트 -> 문자열 변환)
        tags = snippet.get('tags', [])
        tags_str = ",".join(tags) if tags else ""

        # 5. 통계 (없을 경우 0으로 처리)
        view_count = int(stats.get('viewCount', 0))
        like_count = int(stats.get('likeCount', 0))
        comment_count = int(stats.get('commentCount', 0))

        # 딕셔너리로 리턴
        return {
            '수집시간': collection_time,
            '제목': snippet['title'],
            '업로드일': upload_date,
            '영상길이(초)': duration_seconds,
            '태그': tags_str,
            '조회수': view_count,
            '좋아요수': like_count,
            '댓글수': comment_count
        }

    except Exception as e:
        print(f"에러 발생: {e}")
        return None

def save_to_excel(data):
    """가져온 데이터를 엑셀 파일에 저장합니다."""
    if not data:
        return

    # 데이터프레임(표) 생성 (리스트로 감싸야 함)
    new_df = pd.DataFrame([data])

    # 파일이 존재하는지 확인
    if os.path.exists(FILE_NAME):
        # 기존 파일이 있으면 불러와서 이어붙이기 (Append)
        existing_df = pd.read_excel(FILE_NAME)
        final_df = pd.concat([existing_df, new_df], ignore_index=True)
        print(f"기존 파일 '{FILE_NAME}'에 새로운 기록을 추가했습니다.")
    else:
        # 파일이 없으면 새로 생성
        final_df = new_df
        print(f"새로운 파일 '{FILE_NAME}'을 생성했습니다.")

    # 엑셀 저장
    final_df.to_excel(FILE_NAME, index=False)
    print("저장 완료!")


if __name__ == "__main__":
    print("데이터 수집을 시작합니다...")
    video_data = get_video_data()
    save_to_excel(video_data)