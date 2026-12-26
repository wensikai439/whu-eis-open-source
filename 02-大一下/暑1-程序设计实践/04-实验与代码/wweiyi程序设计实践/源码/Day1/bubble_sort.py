# -*- coding: utf-8 -*-
"""
Created on Mon Jul  1 21:51:46 2024

@author: [已脱敏]
"""
def bubble_sort(array):
    for i in range(len(array)-1,0,-1):
        exchange=False
        for j in range(0,i):
            if array[j]>array[j+1]:
                array[j],array[j+1]=array[j+1],array[j]
                exchange=True
        if exchange==False:
            break
    return array

if __name__=="__main__":
    a=[6,5,4,3,2,1,9,7,2,4,5,6,5]
    b=bubble_sort(a)
    print(b)
    
