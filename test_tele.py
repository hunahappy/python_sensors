import asyncio
import telegram

async def send_telegram_message(bot_token, chat_id, message):
    """텔레그램 봇을 사용하여 메시지를 보냅니다."""
    try:
        bot = telegram.Bot(token=bot_token)
        await bot.send_message(chat_id=chat_id, text=message)
        print("메시지가 성공적으로 전송되었습니다.")
    except Exception as e:
        print(f"메시지 전송 중 오류 발생: {e}")

if __name__ == '__main__':
    # 아래 값들을 자신의 정보로 수정하여 사용하세요.
    BOT_TOKEN = '7986130191:AAGdCi8hmB5-qHPh0sLHULo-G2sA_aQYRRg' # simsimplant
    CHAT_ID = '8507801778'      # 2. 메시지를 보낼 채팅 ID를 입력하세요.
    message_to_send = "안녕하세요! Python에서 보내는 테스트 메시지입니다."

    asyncio.run(send_telegram_message(BOT_TOKEN, CHAT_ID, message_to_send))
    print("end")