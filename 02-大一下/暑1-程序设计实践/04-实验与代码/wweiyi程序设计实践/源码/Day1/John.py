# -*- coding: utf-8 -*-
"""
Created on Mon Jul  1 21:15:12 2024

@author: [已脱敏]
"""
array=list(range(1,31))
i=1
count=0
while len(array)>15:
    
    if i==9:
        t=count%len(array)
        print(array[t])
        del array[t]
        count=t%len(array)
        i=1
        continue
   # else:
        #print(array[count%len(array)],end=' ')
    i=i+1
    count=count+1
    

for i in array:
    print(i,end=' ')

