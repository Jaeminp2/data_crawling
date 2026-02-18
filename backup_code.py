from googleapiclient.discovery import build
from datetime import datetime
import pandas as pd  # 엑셀을 다루는 핵심 도구
import os  # 파일이 있는지 검사하는 도구

# 1. API 설정
API_KEY = "여기에_발급받은_키를_넣으세요"
youtube = build('youtube', 'v3', developerKey=API_KEY)
VIDEO_ID = "ch4EsgfHOJc"  # 잇섭님 영상 ID

# 저장할 엑셀 파일 이름
FILE_NAME = "youtube_log.xlsx"

def save_to_excel():
    # --- [데이터 수집] ---
    request = youtube.videos().list(
        part="snippet,statistics",
        id=VIDEO_ID
    )
    response = request.execute()

    if "items" not in response:
        print("영상을 찾을 수 없습니다.")
        return

    item = response['items'][0]
    
    # 데이터 추출
    current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    title = item['snippet']['title']
    view_count = int(item['statistics']['viewCount'])
    like_count = int(item['statistics']['likeCount'])
    comment_count = int(item['statistics']['commentCount'])

    # --- [데이터 포장] ---
    # 엑셀의 '한 줄(Row)'을 만듭니다. 딕셔너리 형태가 가장 편합니다.
    new_data = {
        '수집시간': [current_time],
        '영상제목': [title],
        '조회수': [view_count],
        '좋아요': [like_count],
        '댓글수': [comment_count]
    }
    
    # 데이터프레임(엑셀 시트 같은 것)으로 변환
    new_df = pd.read_json
    new_df = pd.DataFrame(new_data)

    # --- [엑셀 저장 로직] ---
    if os.path.exists(FILE_NAME):
        # 1. 파일이 이미 있으면 -> 불러와서 합치기
        existing_df = pd.read_excel(FILE_NAME)
        # 기존 데이터 + 새 데이터 합치기 (concat)
        final_df = pd.concat([existing_df, new_df], ignore_index=True)
        print(f"📂 기존 파일({FILE_NAME})에 데이터를 추가합니다.")
    else:
        # 2. 파일이 없으면 -> 그냥 새 데이터가 최종 데이터
        final_df = new_df
        print(f"✨ 새로운 파일({FILE_NAME})을 생성합니다.")

    # 엑셀 파일로 저장 (index=False는 0,1,2... 같은 불필요한 번호를 뺍니다)
    final_df.to_excel(FILE_NAME, index=False)
    print("✅ 저장 완료!")

if __name__ == "__main__":
    save_to_excel()