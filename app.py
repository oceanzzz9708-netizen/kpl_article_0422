from flask import Flask, render_template, request, jsonify
import requests
import os

app = Flask(__name__)

# ============ 🔑 API 配置 ============
# 在这里填入你的 API 信息，Key 不会暴露给前端用户
API_BASE_URL = os.environ.get('API_BASE_URL', 'https://api.deepseek.com')
API_KEY = os.environ.get('API_API_KEY', 'sk-bda818e85ada494287628a2a1d9defd2')  # ← 填你的 Key
API_MODEL = os.environ.get('API_MODEL', 'deepseek-chat')
# =====================================


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/generate', methods=['POST'])
def generate():
    """接收前端答题结果，代理调用 AI API 生成小说"""
    try:
        data = request.get_json()
        user_answers = data.get('answers', '')

        # 构建提示词
        prompt = f"""你是一位专业的 KPL（王者荣耀职业联赛）电竞小说作家。请根据以下用户的答题结果，创作一篇 1500 字左右的原创 KPL 电竞小甜文，核心读者是年轻女性。

【用户答题结果】
{user_answers}

【写作要求】
# 角色设定
你是一位擅长创作“第一人称恋爱代入感”的 KPL 同人文写手，文风细腻，擅长捕捉心动瞬间和宿命感。

# 任务
根据用户的答题结果，以用户（主人公A）的视角，创作一篇1500字左右的KPL电竞短篇小说。

【用户档案】
{user_answers}

【核心创作指令】

1.  **视角与代入感 (最重要)**：
    - 全程使用 **“我”** (用户) 和 **“他”** (所选选手) 的人称。
    - 重点描绘“我”的内心活动、微妙的情绪变化（如：心跳加速、指尖发麻、移不开眼的注视），而非宏观的比赛解说。

2.  **人物关系与“糖分”**：
    - 根据用户选择的剧情偏好（如：甜蜜日常/强强对抗），构建你与他的专属关系。
    - **关键原则：“在电竞的背景下谈恋爱，而不是在恋爱中插播电竞”**。所有互动（如双排、复盘、握手、采访）都要服务于两人关系的递进，制造“只有我们俩知道”的秘密氛围。

3.  **场景选择（三选一或融合）**：
    - **高光时刻**：在你/他夺冠的巅峰时刻，通过一个细节（如对视、递水）展现你是他唯一的“例外”。
    - **私密空间**：深夜空无一人的训练室、双排时的语音频道、只有两人的电梯间，制造独处的暧昧感。
    - **宿命羁绊**：你曾是他的粉丝/青训队友，通过努力终于站到了他身边，成为他最信赖的搭档。

4.  **文笔与氛围**：
    - 使用细腻的环境描写烘托情绪（如：屏幕的微光、耳机的电流声、深夜的风）。
    - 适当使用KPL圈内梗或赛场细节（如英雄技能、团战术语）来营造真实感，但要确保外行也能看懂。

5.  **结尾要求**：
    - 结尾需升华情感，落在“我与他”关系的未来期许或一个坚定的承诺上。
    - 最后加上一句签名：`✨ 本故事由 AI 为你专属生成，愿你在 KPL 的宇宙里闪闪发光 ✨`

现在请开始创作小说："""

        # 调用 AI API
        endpoint = f"{API_BASE_URL.rstrip('/')}/chat/completions"
        response = requests.post(
            endpoint,
            headers={
                'Content-Type': 'application/json',
                'Authorization': f'Bearer {API_KEY}'
            },
            json={
                'model': API_MODEL,
                'messages': [
                    {
                        'role': 'system',
                        'content': '你是一位擅长写 KPL 电竞题材小说的专业作家，文笔优美，善于塑造人物和营造氛围。特别擅长以双主角视角展开故事，让两位主人公的互动成为故事的核心看点。'
                    },
                    {
                        'role': 'user',
                        'content': prompt
                    }
                ],
                'temperature': 0.9,
                'max_tokens': 2000
            },
            timeout=60
        )

        if response.status_code != 200:
            error_data = response.json().get('error', {})
            raise Exception(error_data.get('message', f'API 返回错误: HTTP {response.status_code}'))

        result = response.json()
        novel = result['choices'][0]['message']['content']

        if not novel or not novel.strip():
            raise Exception('AI 返回的内容为空')

        return jsonify({'novel': novel.strip()})

    except requests.exceptions.Timeout:
        return jsonify({'error': '请求超时，请稍后重试'}), 504
    except requests.exceptions.RequestException as e:
        return jsonify({'error': f'网络请求失败: {str(e)}'}), 500
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
