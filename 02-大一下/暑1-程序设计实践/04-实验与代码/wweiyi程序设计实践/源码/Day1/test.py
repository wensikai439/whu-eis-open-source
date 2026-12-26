# -*- coding: utf-8 -*-
"""
Created on Mon Jul  1 23:12:19 2024

@author: [已脱敏]
"""
import numpy as np
structured_arr = np.array([(1, 'First', 0.5), (2, 'Second', 1.3)],
                          dtype=[('id', 'i4'), ('position', 'a6'), ('value', 'f4')])
print(structured_arr[0]['position'])  # 输出第一个元素的'position'字段