from config import *
import json


VACP_TABLE = """
Visual:
  0.0: No Visual Activity
  1.0: Visually Register/Detect (detect occurrence of image)
  3.0: Visually Inspect/Check (discrete inspection/static condition)
  4.0: Visually Locate/Align (selective orientation)
  4.4: Visually Track/Follow (maintain orientation)
  5.0: Visually Discriminate (detect visual difference)
  5.1: Visually Read (symbol)
  6.0: Visually Scan/Search/Monitor (continuous/serial inspection, multiple conditions)

Auditory:
  0.0: No Auditory Activity
  1.0: Detect/Register Sound (detect occurrence of sound)
  2.0: Orient to Sound (general orientation/attention)
  3.0: Interpret Semantic Content (speech, simple, 1–2 words)
  4.2: Orient to Sound (selective orientation/attention)
  4.3: Verify Auditory Feedback (detect occurrence of anticipated sound)
  6.0: Interpret Semantic Content (complex, sentence)
  6.6: Discriminate Sound Characteristics (detect auditory differences)
  7.0: Interpret Sound Patterns (pulse rates, etc.)

Cognitive:
  0.0: No Cognitive Activity
  1.0: Automatic (simple association)
  1.2: Alternative Selection
  4.6: Evaluation/Judgment (consider single aspect)
  5.0: Sign/Signal Recognition
  5.3: Encoding/Decoding, Recall
  6.8: Evaluation/Judgment (consider several aspects)
  7.0: Estimation, Calculation, Conversion

Fine motor:
  0.0: No Fine Motor Activity
  2.2: Discrete Actuation (button, toggle, trigger)
  2.6: Continuous Adjustive (flight controls, sensor control)
  4.6: Manipulative (tracking)
  5.5: Discrete Adjustment (rotary, vertical thumbwheel, lever position)
  6.5: Symbolic Production (writing)
  7.0: Serial Discrete Manipulation (keyboard entries)

Gross motor:
  0.0: No Gross Motor Activity
  1.0: Walking on level terrain
  2.0: Walking on uneven terrain
  3.0: Jogging on level terrain
  3.5: Heavy lifting
  5.0: Jogging on uneven terrain
  6.0: Complex climbing

Speech:
  0.0: No speech activity
  2.0: Simple (1–2 words)
  4.0: Complex (Sentence)

Tactile:
  0.0: No tactile activity
  1.0: Alerting
  2.0: Simple discrimination
  4.0: Complex symbolic information
"""

system_prompt = f"""
    你是一名航空人因工程专家。请根据以下 VACP 评分标准，对给定的飞行元操作进行资源需求评分。
    VACP 评分标准：{VACP_TABLE}
    要求：
    1. 仅输出一个合法的 JSON 对象，不要任何额外文字、解释或 Markdown。
    2. 键必须是以下7个通道之一（严格拼写）：
   ["Visual", "Auditory", "Cognitive", "Fine motor", "Gross motor", "Speech", "Tactile"]
    3. 值必须是 VACP 表中列出的精确数值（如 6.0, 5.1, 2.2），不能编造或估算。
    4. 如果某个通道未使用，请不要包含该键。
    5. 只考虑该元操作本身，不考虑其他任务。
"""

def get_score(meta_op: str):
    user_prompt = f'元操作描述："{meta_op}"\n\n请输出 JSON：'

    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.0,  # 降低随机性，提高一致性
            max_tokens=200,
            response_format={"type": "json_object"}  # 强制 JSON 输出
        )
        content = response.choices[0].message.content.strip()

        #解析JSON
        try:
            json_result = json.loads(content)
            #print(f'json: {json_result}')
        except json.JSONDecodeError:
            # 如果模型没严格输出 JSON，尝试提取
            import re
            json_match = re.search(r"\{.*\}", content, re.DOTALL)
            if json_match:
                json_result = json.loads(json_match.group())
            else:
                raise ValueError(f"无法解析 JSON: {content}")

        channels = {
            "Visual", "Auditory", "Cognitive",
            "Fine motor", "Gross motor", "Speech", "Tactile"
        }
        result = {}
        for k, v in json_result.items():
            if k in channels:
                # 确保值是数字
                result[k] = float(v)
        return result
    except Exception as e:
        print(f"[错误] 生成 VACP 评分失败: {e}")
        return {}

if __name__ == '__main__':
    meta_op="正常巡航"
    #meta_op="L/G DOORS NOT CLOSED **If aircraft speed is below 220 knots and the L/G lever is UP:** 1. **L/G**: RECYCLE **IF UNSUCCESSFUL:** 1. **MAX SPEED**: 250/.60 **STATUS** - INOP SYS - L/G DOOR - **MAX SPEED**: 250/.60 - INCREASED FUEL CONSUMPTION ---"
    result=get_score(meta_op)
    print(result)