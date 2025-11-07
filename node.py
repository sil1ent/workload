import numpy as np
from vacp import *
import json
import os

channels = [
        "Visual",
        "Auditory",
        "Cognitive",
        "Fine motor",
        "Gross motor",
        "Speech",
        "Tactile"
    ]

def meta_vector(op: dict) -> np.ndarray:
    """将操作字典转为 7 维向量"""
    return np.array([op.get(ch, 0.0) for ch in channels])

conflict_matrix = np.array([
    [0.8, 0.4, 0.5, 0.5, 0.2, 0.2, 0.4],  # Visual
    [0.4, 0.8, 0.5, 0.2, 0.1, 0.6, 0.4],  # Auditory
    [0.5, 0.5, 0.8, 0.4, 0.2, 0.4, 0.5],  # Cognitive
    [0.5, 0.2, 0.4, 0.8, 0.6, 0.5, 0.5],  # Fine motor
    [0.2, 0.1, 0.2, 0.6, 0.4, 0.4, 0.5],  # Gross motor
    [0.2, 0.6, 0.4, 0.5, 0.4, 1.0, 0.2],  # Speech
    [0.4, 0.4, 0.5, 0.5, 0.5, 0.2, 0.8]  # Tactile
], dtype=float)

def cal_node(meta):
    # 总资源向量 R
    total_resources = {ch: 0.0 for ch in channels}
    for op in meta:
        for ch in channels:
            total_resources[ch] += op.get(ch, 0.0)
    R = np.array([total_resources[ch] for ch in channels])  # shape: (7,)

    self_demand = np.sum(R)
    print('结点资源总和:', self_demand)

    # 计算冲突
    mata_vector = [meta_vector(op) for op in meta]
    n_work = len(mata_vector)
    n_ch = len(channels)
    conflict = 0.0
    if n_work >= 2:
        # 遍历所有无序任务对 (i, j), i < j
        for i in range(n_work):
            for j in range(i + 1, n_work):
                A = mata_vector[i]
                B = mata_vector[j]
                # 计算任务 i 和 j 之间的冲突
                for ci in range(n_ch):
                    for cj in range(n_ch):  # ← i <= j
                        if A[ci] > 0 and B[cj] > 0:
                            c_ij = conflict_matrix[ci, cj]
                            if c_ij > 0:
                                conflict += c_ij * (A[ci] + B[cj])
                                print(f"冲突:{conflict:.2f}=系数：{c_ij}*(巡航meta:{A[ci]} + 新增meta:{B[cj]})")

    TC_node = self_demand + conflict
    print(f'TC_node: {TC_node}=self_demand: {self_demand}+conflict: {conflict}')
    return TC_node
    return TC_node

if __name__ == "__main__":

    meta = [
        {"Visual": 6.0, "Auditory": 3.0, "Cognitive": 4.6, "Fine motor": 2.2}
    ]
    print(f'巡航meta: {meta}')
    result = cal_node(meta)
    print(f"巡航TC_node = {result:.2f}")

    meta_op = "L/G DOORS NOT CLOSED **If aircraft speed is below 220 knots and the L/G lever is UP:** 1. **L/G**: RECYCLE **IF UNSUCCESSFUL:** 1. **MAX SPEED**: 250/.60 **STATUS** - INOP SYS - L/G DOOR - **MAX SPEED**: 250/.60 - INCREASED FUEL CONSUMPTION ---"
    add_meta = get_score(meta_op)
    print(f'手册信息: {meta_op}')
    print(f'手册add_meta = {add_meta}')

    new_meta = meta + [add_meta]
    new_result = cal_node(new_meta)
    print(f"手册warningTC_node = {new_result:.2f}")

    meta_op1 ='''
    - Step 1: L/G: RECYCLE  
    - Step 2: IF UNSUCCESSFUL, MAX SPEED: 250/.60
    '''
    add_meta1 = get_score(meta_op1)
    print(f'大模型输出: {meta_op1}')
    print(f'llm_add_meta = {add_meta1}')

    new_meta1 = meta + [add_meta1]
    new_result1 = cal_node(new_meta1)
    print(f"llm_warningTC_node = {new_result1:.2f}")