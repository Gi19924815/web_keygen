import streamlit as st
import hashlib
import datetime

# ========================================================
# 🔒 核心安全配置区
# ========================================================
# 1. 您的网页访问密码（请务必改成一个您记得住的密码）
WEB_PASSWORD = "laoying_admin_888" 

# 2. 必须和您桌面客户端 app.py 里一模一样的盐值！
SECRET_SALT = "LAOYING_EARTH_PRO_2026"
# ========================================================

def check_password():
    """验证网页访问密码的拦截器"""
    if "password_correct" not in st.session_state:
        st.session_state["password_correct"] = False

    if not st.session_state["password_correct"]:
        st.markdown("<h2 style='text-align: center;'>🔒 发卡系统已加密</h2>", unsafe_allow_html=True)
        st.markdown("<p style='text-align: center; color: gray;'>请输入管理员密码以访问云端算号中心</p>", unsafe_allow_html=True)
        
        pwd_input = st.text_input("访问密码", type="password", key="pwd_input")
        
        if st.button("🔑 登 录", use_container_width=True):
            if pwd_input == WEB_PASSWORD:
                st.session_state["password_correct"] = True
                st.rerun() 
            else:
                st.error("❌ 密码错误，您无权访问！")
        return False
    return True

# 只有密码输入正确，才会往下执行显示真正的界面
if not check_password():
    st.stop()  

def generate_key(machine_code, duration_type):
    """带时间戳的算号算法"""
    machine_code = machine_code.strip().upper()
    base_date = datetime.date(2024, 1, 1)

    # 计算增量天数
    if duration_type == "7天 体验卡": days = 7
    elif duration_type == "30天 月卡": days = 30
    elif duration_type == "90天 季卡": days = 90
    elif duration_type == "365天 年卡": days = 365
    else: days = 30000 # 永久 (约82年)

    target_date = datetime.date.today() + datetime.timedelta(days=days)
    days_since_base = (target_date - base_date).days
    days_hex = f"{days_since_base:04X}"

    raw_str = machine_code + days_hex + SECRET_SALT
    key_hash = hashlib.md5(raw_str.encode('utf-8')).hexdigest().upper()
    
    final_key = f"{days_hex}-{key_hash[:4]}-{key_hash[4:8]}-{key_hash[8:12]}"
    return final_key, target_date

# --- 网页界面设计 ---
st.title("🚀 GE 电影级航线 - 订阅制发卡中心")
st.markdown("---")
st.info("💡 **操作提示：** 在此处填入客户机器码并选择套餐，生成带时间限制的 16 位授权码。")

machine_code = st.text_input("💻 请输入客户机器码 (如 GE-ABCDEF12):", max_chars=20)

duration_options = ["7天 体验卡", "30天 月卡", "90天 季卡", "365天 年卡", "永久买断"]
duration = st.selectbox("⏳ 请选择授权时长:", duration_options, index=1)

if st.button("⚡ 立即生成专属授权码", type="primary", use_container_width=True):
    if not machine_code:
        st.warning("⚠️ 请先输入机器码！")
    else:
        activation_key, exp_date = generate_key(machine_code, duration)
        
        st.success("🎉 生成成功！")
        
        exp_str = "永久有效" if duration == "永久买断" else exp_date.strftime("%Y年%m月%d日")
        st.caption(f"📅 该激活码有效期至：**{exp_str}**")
        
        st.code(activation_key, language="text")
        
        st.markdown("""
        **发送给客户的话术：**
        > "感谢您的支持！这是您的专属订阅授权码，直接在软件激活窗口粘贴并验证即可。祝您创作顺利！"
        """)