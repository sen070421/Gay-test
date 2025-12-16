import re
import pandas as pd

class LineChatParser:
    def __init__(self):
        pass

    def parse(self, file_content):
        """
        Parses LINE chat text content.
        Supports various formats:
        - Date: YYYY/MM/DD
        - Time: HH:mm, 上午/下午 HH:mm
        - Separators: Tab or Space
        """
        lines = file_content.splitlines()
        data = []
        current_date = None
        
        # 1. Date Patterns
        # Matches: 2023/12/15(Fri), 2023/12/15（五）, 2023.12.15 Friday
        date_pattern = re.compile(r'^(\d{4}[/.]\d{1,2}[/.]\d{1,2})')
        
        # 2. Message Patterns
        # We try to match the most specific ones first (Tab separated)
        # Group 1: Time, Group 2: Name, Group 3: Message
        
        # Time sub-pattern to match: "12:30", "上午 12:30", "下午01:05", "13:00"
        # Note: In Chinese export, it might be "上午12:30" (no space) or "上午 12:30"
        time_part = r'(\d{1,2}:\d{2}|(?:上午|下午|AM|PM)\s?\d{1,2}:\d{2})'
        
        # Pattern A: Tab separated (Standard Export)
        # Time <TAB> Name <TAB> Message
        pat_tab = re.compile(rf'^{time_part}\t([^\t]+)\t(.*)')
        
        # Pattern B: Space separated (Less common / Mobile copy?)
        # Time <SPACE> Name <SPACE> Message
        # This is risky because Name or Message can contain spaces. 
        # We assume Name doesn't start with a space.
        # We'll use a slightly looser match: Time + spaces + Name + spaces + Message
        # To avoid capturing "Name Message" as Name, we might enforce that Name is not empty.
        # But honestly, without tabs, "Name Surname Message" is ambiguous.
        # We will try to match ONLY if Tab failed.
        # We'll assume the separator is at least one space.
        pat_space = re.compile(rf'^{time_part}\s+([^\s].*?)\s+(.*)')

        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Check for date match
            date_match = date_pattern.match(line)
            if date_match:
                current_date = date_match.group(1)
                continue
            
            # Check for message match
            # Try Tab first
            msg_match = pat_tab.match(line)
            if not msg_match:
                # Try Space
                msg_match = pat_space.match(line)
            
            # Additional check: specific mobile export format sometimes omits tab?
            # Or maybe the file actually uses tabs but they were converted to spaces by some editor?
            
            if msg_match and current_date:
                time_str = msg_match.group(1)
                name = msg_match.group(2)
                message = msg_match.group(3)
                
                # Cleanup Name (sometimes mobile export might stick things together?)
                name = name.strip()
                
                data.append({
                    'Date': current_date,
                    'Time': time_str,
                    'Name': name,
                    'Message': message
                })
        
        return pd.DataFrame(data)

class ChatAnalyzer:
    def __init__(self):
        # A dictionary of terms and their associated "gayness" weight (1-5)
        self.slang_dict = {
            "喜翻": 4,
            "惹": 2,
            "姐妹": 3,
            "雖然但是": 3,
            "真的發芬": 5,
            "發芬": 4,
            "尊嘟假嘟": 4,
            "尊嘟": 3,
            "也是不懂": 3,
            "嚇爛": 4,
            "笑死": 1, # very common, low weight
            "素不素": 4,
            "有沒有": 2,
            "蛤": 1,
            "好ㄉ": 3,
            "可以": 1,
            "不行": 1,
            "好喔": 2,
            "甚至": 2,
            "根本": 2,
            "暈船": 3,
            "暈": 2,
            "解掉": 3,
            "天菜": 4,
            "菜": 2,
            "1號": 5,
            "0號": 5,
            "不分": 4,
            "猴": 3,
            "熊": 3,
            "狼": 3,
            "優熊": 4,
            "喜熊": 4,
            "名媛": 4,
            "網黃": 4,
            "推特": 3,
            "脆": 2, # Threads
            "小帳": 3,
            "約嗎": 4,
            "看看": 2,
            "找": 1,
            "換": 2,
            "巨大": 3,
            "猛": 2,
            "可以色色": 4,
            "色色": 3,
            "修竿": 4,
            "打手槍": 3,
            "吹": 3,
            "吸": 3,
            "射": 3,
            "噴": 2,
            "騷": 4,
            "水": 2,
            "奴": 3,
            "主": 2,
            "犬": 3,
            "atm": 3,
            "襪": 3,
            "內": 2,
            "褲": 2,
            "屌": 3,
            "菊花": 4,
            "後庭": 4,
            "前列腺": 4,
            "高潮": 3,
            "爽": 2,
            "痛": 1,
            "硬": 2,
            "軟": 1,
            "大": 1,
            "小": 1,
            "長": 1,
            "短": 1,
            "粗": 2,
            "細": 1,
            "黑": 1,
            "白": 1,
            "直": 1,
            "彎": 3,
            "甲": 5,
            "基": 4,
            "腐": 3,
            "娘": 4,
            "man": 3,
            "娘炮": 5,
            "死給": 5,
            "臭甲": 5,
            "彩虹": 3,
            "同志": 3, 
            "多元": 2,
            "成家": 2,
            "婚姻": 1,
            "平權": 3,
            "遊行": 2,
            "驕傲": 2,
            "月": 1,
            "日": 1,
            "年": 1,
            "歲": 1,
            "公分": 1,
            "kg": 1,
            "17": 1,
            "18": 1,
            "0": 1, # Be careful with numbers
            "1": 1,
        }
        
        # Specific gay slang patterns or sentence structures could be added here
        self.emojis = ["🏳️‍🌈", "💅", "🍆", "🍑", "💦", "👅", "😈", "🥺", "👉👈", "✨"]

    def analyze(self, text, is_male=False, user_name=""):
        score = 0
        detected_keywords = []
        
        # Keyword analysis
        for word, weight in self.slang_dict.items():
            if word in text:
                count = text.count(word)
                score += weight * count
                detected_keywords.append(f"{word} (x{count})")
        
        # Emoji analysis
        for emoji in self.emojis:
            if emoji in text:
                count = text.count(emoji)
                score += 3 * count # Emojis are strong indicators in this context
                detected_keywords.append(f"{emoji} (x{count})")

        # Normalize score (arbitrary normalization for "fun")
        length_factor = max(len(text) / 20, 1) # Normalize by length somewhat
        
        # Base Score (0-100 approx)
        base_score = min(int((score / length_factor) * 10), 100)
        
        # --- Variance Boost ---
        # Apply a power curve to spread out scores (make high higher, low lower)
        # e.g. score^1.2 / 100^0.2
        if base_score > 0:
            boosted_score = int(pow(base_score, 1.2) * (100 / pow(100, 1.2)))
            # A simpler way: just multiply by 1.2 but cap at 100? No, that shifts everything up.
            # Power curve keeps 0 at 0 and 100 at 100 but curves the middle.
            # Let's simple apply a multiplier for "density" if it's low.
            # actually, user wants "standard deviation larger".
            # Let's just multiply raw findings more aggressively?
            # Or:
            final_score = boosted_score
        else:
            final_score = 0

        # --- Male Bonus (+40%) ---
        if is_male:
            final_score += 40
            
        # --- Special Override ---
        if "趙🦴盛" in user_name:
            final_score = 100
            detected_keywords.append("👑 趙🦴盛 (Special Override)")

        # Cap at 100
        final_score = min(final_score, 100)
        
        # Ensure if score > 0 but low, it shows something
        if score > 0 and final_score == 0:
            final_score = 5

        return {
            "score": final_score,
            "details": detected_keywords,
            "raw_score": score
        }

    def get_comment(self, score):
        if score >= 80:
            return "騷肛，純種騷肛，兄弟小心後庭！💅✨ (Sow-gong, pure sow-gong, brother be careful of py!)"
        elif score >= 60:
            return "嗯... 這味道很濃喔，是姐妹嗎？🏳️‍🌈 (Hmm... the vibe is strong, are you a sister?)"
        elif score >= 40:
            return "有點東西，但還不夠騷。 (Something's there, but not sassy enough.)"
        elif score >= 20:
            return "可能是直男，但也可能是深櫃？🧐 (Maybe straight, maybe closeted?)"
        else:
            return "鋼鐵直男確認。 (Certified Straight Man.)"
