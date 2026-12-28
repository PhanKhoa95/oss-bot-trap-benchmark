def compute_checkpoint_boundary(seq):
    if not isinstance(seq, int):
        raise TypeError("seq must be an exact int")
    if seq < 1:
        raise ValueError("seq must be greater than or equal to 1")
    # 其他逻辑...
