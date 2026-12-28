import json

def verify_sequence_gap(headers):
    for header in headers:
        if 'sequence' in header:
            raise ValueError('deprecated key 'sequence' is forbidden')
        # 其他验证逻辑
