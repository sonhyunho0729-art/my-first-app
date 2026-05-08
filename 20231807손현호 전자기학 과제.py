import streamlit as st
import pandas as pd
import itertools
import re
import matplotlib.pyplot as plt
import platform

# --- 한글 폰트 설정 (운영체제에 따라 그래프의 한글 깨짐 방지) ---
if platform.system() == 'Windows':
    plt.rcParams['font.family'] = 'Malgun Gothic'
elif platform.system() == 'Darwin': # Mac OS
    plt.rcParams['font.family'] = 'AppleGothic'
else:
    plt.rcParams['font.family'] = 'NanumGothic' # Linux 환경
plt.rcParams['axes.unicode_minus'] = False 


# 1. 웹 페이지 기본 설정
st.set_page_config(page_title="디지털 논리회로 학습 도우미", page_icon="⚡", layout="centered")

st.title("⚡ 디지털 논리회로 학습 도우미")
st.markdown("기본 논리 게이트의 원리를 학습하거나, 직접 불리언 수식을 입력해 진리표와 파형을 확인해 보세요.")

# ==========================================
# 📊 타이밍 다이어그램을 그리는 전용 함수 정의 (3단계 추가 핵심!)
# ==========================================
def draw_timing_diagram(df, title):
    # 데이터프레임의 열(Column) 이름들 추출 (입력 A, 입력 B, 출력 Y 등)
    cols = df.columns
    num_cols = len(cols)
    
    # 변수 개수만큼 세로로 여러 개의 그래프 영역(Subplots)을 생성
    # sharex=True로 설정하여 모든 그래프가 X축(시간)을 공유하도록 함
    fig, axes = plt.subplots(nrows=num_cols, ncols=1, figsize=(8, 1.5 * num_cols), sharex=True)
    
    # 그래프가 1개일 경우를 대비해 리스트 형태로 묶어줌
    if num_cols == 1:
        axes = [axes]
        
    # X축(시간) 설정: 파형을 마지막 끝까지 그리기 위해 데이터 길이보다 1칸 더 길게 설정
    x = range(len(df) + 1) 
    
    for i, col in enumerate(cols):
        # 파형이 중간에 끊기지 않고 끝까지 이어지도록 마지막 값을 한 번 더 복사해서 추가
        y = list(df[col]) + [df[col].iloc[-1]] 
        
        # step() 함수: where='post'를 쓰면 디지털 신호처럼 직각으로 꺾이는 계단형 파형이 그려짐
        axes[i].step(x, y, where='post', color='#1f77b4', linewidth=2.5)
        
        # Y축 범위 및 눈금 설정 (0과 1만 딱 떨어지게 보이도록 여백 확보)
        axes[i].set_ylim(-0.2, 1.2)
        axes[i].set_yticks([0, 1]) 
        
        # Y축 라벨(변수명)이 가로로 똑바로 보이게 회전(rotation=0)
        axes[i].set_ylabel(col, fontsize=12, rotation=0, labelpad=40, va='center')
        axes[i].grid(True, linestyle='--', alpha=0.5) # 점선 그리드 추가
        
    plt.xlabel("Time Step (클럭)", fontsize=10)
    plt.suptitle(f"[{title}] 타이밍 다이어그램", y=1.02, fontsize=14, fontweight='bold')
    plt.tight_layout()
    
    return fig

# 2. 탭(Tabs) 생성
tab1, tab2 = st.tabs(["기본 논리 게이트 (1단계)", "사용자 정의 수식 (2단계)"])

# ==========================================
# 탭 1: 기본 논리 게이트
# ==========================================
with tab1:
    st.header("⚙️ 기본 논리 게이트 학습")
    
    gate_options = ["AND", "OR", "NAND", "NOR", "XOR"]
    selected_gate = st.selectbox("학습할 게이트를 선택하세요:", gate_options, key="gate_select")

    gate_data = {
        "AND": {"description": "모든 입력이 1(True)일 때만 1을 출력합니다.", "expression": "Y = A · B", "output": [0, 0, 0, 1]},
        "OR": {"description": "입력 중 하나라도 1(True)이면 1을 출력합니다.", "expression": "Y = A + B", "output": [0, 1, 1, 1]},
        "NAND": {"description": "AND 게이트의 반대. 모든 입력이 1일 때만 0을 출력합니다.", "expression": "Y = (A · B)'", "output": [1, 1, 1, 0]},
        "NOR": {"description": "OR 게이트의 반대. 입력 중 하나라도 1이면 0을 출력합니다.", "expression": "Y = (A + B)'", "output": [1, 0, 0, 0]},
        "XOR": {"description": "두 입력이 서로 다를 때만 1을 출력합니다.", "expression": "Y = A ⊕ B", "output": [0, 1, 1, 0]}
    }

    current_gate_info = gate_data[selected_gate]

    st.divider()
    st.write(f"**설명:** {current_gate_info['description']}")
    st.write(f"**논리식:** `{current_gate_info['expression']}`")

    st.subheader(f"📊 {selected_gate} 진리표 및 파형")
    
    truth_table_dict = {
        "입력 A": [0, 0, 1, 1],
        "입력 B": [0, 1, 0, 1],
        "출력 Y": current_gate_info["output"]
    }
    df = pd.DataFrame(truth_table_dict)
    df.index = [""] * len(df)
    
    # 진리표 출력
    st.table(df)
    
    # 3단계 기능: 파형 출력 (탭 1에도 적용)
    fig1 = draw_timing_diagram(df, selected_gate)
    st.pyplot(fig1)

# ==========================================
# 탭 2: 사용자 정의 수식 계산기
# ==========================================
with tab2:
    st.header("🧮 사용자 정의 불리언 수식 계산기")
    st.info("💡 **입력 방법**: 변수는 대문자(A, B, C 등) 사용, 연산자는 `and`, `or`, `not` 소문자 입력. 괄호 `()` 사용 가능\n\n예시: `A and (B or not C)`")
    
    user_expr = st.text_input("불리언 수식을 입력하세요:", value="A and (B or C)")
    
    if user_expr:
        try:
            variables = sorted(list(set(re.findall(r'\b[A-Z]\b', user_expr))))
            
            if not variables:
                st.warning("수식에 변수(대문자 알파벳)가 포함되어 있지 않습니다.")
            else:
                combinations = list(itertools.product([0, 1], repeat=len(variables)))
                results = []
                for combo in combinations:
                    env = dict(zip(variables, combo))
                    res = eval(user_expr, {"__builtins__": None}, env)
                    row = list(combo) + [int(bool(res))]
                    results.append(row)
                
                columns = variables + ["출력 Y"]
                df_custom = pd.DataFrame(results, columns=columns)
                df_custom.index = [""] * len(df_custom)
                
                st.divider()
                st.subheader(f"📊 `{user_expr}`의 진리표 및 파형")
                
                # 진리표 출력
                st.table(df_custom)
                
                # 3단계 기능: 파형 출력 (사용자가 입력한 수식에 맞춰 동적으로 생성!)
                fig2 = draw_timing_diagram(df_custom, user_expr)
                st.pyplot(fig2)
                
        except Exception as e:
            st.error(f"수식을 계산하는 중 오류가 발생했습니다. 문법에 맞게 입력했는지 확인해 주세요.")