import streamlit as st
from google import genai
from google.genai import types

# 페이지 설정
st.set_page_config(
    page_title="AI 영상 판별 챗봇",
    page_icon="🎥",
    layout="centered"
)

st.title("🎥 AI 영상 판별 챗봇")
st.caption("영상의 특징을 설명하면 AI 생성 영상 여부를 판단하는 데 도움을 드립니다.")

# API 키 로드
try:
    api_key = st.secrets["GEMINI_API_KEY"]
except Exception:
    st.error("GEMINI_API_KEY가 설정되지 않았습니다.")
    st.stop()

# Gemini 클라이언트 생성
try:
    client = genai.Client(api_key=api_key)
except Exception as e:
    st.error(f"Gemini 초기화 오류: {e}")
    st.stop()

# 채팅 기록 초기화
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": (
                "안녕하세요! 🎥\n\n"
                "영상에서 보이는 특징을 설명해 주세요.\n"
                "AI 생성 영상일 가능성을 분석해 드립니다.\n\n"
                "예시:\n"
                "- 손가락이 이상하게 보임\n"
                "- 입 모양과 음성이 맞지 않음\n"
                "- 배경이 순간적으로 변함"
            )
        }
    ]

# 기존 대화 출력
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# 사용자 입력
prompt = st.chat_input("영상 특징을 설명해 주세요")

if prompt:
    # 사용자 메시지 저장
    st.session_state.messages.append(
        {"role": "user", "content": prompt}
    )

    with st.chat_message("user"):
        st.markdown(prompt)

    # 대화 기록 구성
    history_text = ""

    for msg in st.session_state.messages:
        role = "사용자" if msg["role"] == "user" else "챗봇"
        history_text += f"{role}: {msg['content']}\n"

    system_prompt = f"""
당신은 AI 영상 판별 전문가입니다.

목표:
- 사용자가 설명한 영상 특징을 분석한다.
- AI 생성 영상일 가능성을 판단한다.
- 확실하지 않으면 추정이라고 명시한다.
- 허위 단정을 하지 않는다.
- 다음 형식으로 답변한다.

답변 형식:
1. 관찰 포인트
2. AI 생성 영상 가능성
3. 추가 확인 방법

대화 기록:
{history_text}
"""

    with st.chat_message("assistant"):
        try:
            with st.spinner("분석 중..."):

                response = client.models.generate_content(
                    model="gemini-2.5-flash-lite",
                    contents=system_prompt
                )

                answer = response.text

                st.markdown(answer)

                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": answer
                    }
                )

        except Exception as e:
            error_msg = (
                f"오류가 발생했습니다.\n\n"
                f"내용: {str(e)}"
            )

            st.error(error_msg)

            st.session_state.messages.append(
                {
                    "role": "assistant",
                    "content": error_msg
                }
            )
