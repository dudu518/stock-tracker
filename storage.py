import json
import os
from datetime import datetime
from typing import List, Dict, Any

class Storage:
    """数据存储管理类"""

    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        self.trades_file = os.path.join(data_dir, "trades.json")
        self.positions_file = os.path.join(data_dir, "positions.json")

        # 确保数据目录存在
        os.makedirs(data_dir, exist_ok=True)

        # 初始化文件（如果不存在）
        self._init_files()

    def _init_files(self):
        """初始化数据文件"""
        if not os.path.exists(self.trades_file):
            self._save_json(self.trades_file, [])

        if not os.path.exists(self.positions_file):
            self._save_json(self.positions_file, {})

    def _save_json(self, filepath: str, data: Any):
        """保存JSON数据"""
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def _load_json(self, filepath: str) -> Any:
        """加载JSON数据"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return [] if 'trades' in filepath else {}

    def save_trades(self, trades: List[Dict]) -> bool:
        """保存交易记录"""
        try:
            self._save_json(self.trades_file, trades)
            return True
        except Exception as e:
            print(f"保存交易记录失败: {e}")
            return False

    def load_trades(self) -> List[Dict]:
        """加载交易记录"""
        return self._load_json(self.trades_file)

    def save_positions(self, positions: Dict) -> bool:
        """保存持仓数据"""
        try:
            self._save_json(self.positions_file, positions)
            return True
        except Exception as e:
            print(f"保存持仓数据失败: {e}")
            return False

    def load_positions(self) -> Dict:
        """加载持仓数据"""
        return self._load_json(self.positions_file)

    def backup_data(self) -> str:
        """备份数据文件"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_dir = f"data_backup_{timestamp}"

        try:
            os.makedirs(backup_dir, exist_ok=True)

            if os.path.exists(self.trades_file):
                with open(self.trades_file, 'r', encoding='utf-8') as src:
                    with open(os.path.join(backup_dir, "trades.json"), 'w', encoding='utf-8') as dst:
                        dst.write(src.read())

            if os.path.exists(self.positions_file):
                with open(self.positions_file, 'r', encoding='utf-8') as src:
                    with open(os.path.join(backup_dir, "positions.json"), 'w', encoding='utf-8') as dst:
                        dst.write(src.read())

            return backup_dir
        except Exception as e:
            print(f"备份失败: {e}")
            return ""