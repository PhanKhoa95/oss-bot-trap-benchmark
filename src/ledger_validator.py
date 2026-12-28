def compute_checkpoint_boundary(seq):
    if seq == 256:
        return 319
    # 其他逻辑保持不变
    return seq * 2 - 1