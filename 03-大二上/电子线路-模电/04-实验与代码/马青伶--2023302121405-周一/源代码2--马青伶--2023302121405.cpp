#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    long long* data;
    int size;
    int capacity;
    int is_max_heap;
} heap_t;

heap_t* heap_new(int capacity, int is_max_heap) {
    heap_t* heap = (heap_t*)malloc(sizeof(heap_t));
    heap->data = (long long*)malloc(capacity * sizeof(long long));
    heap->size = 0;
    heap->capacity = capacity;
    heap->is_max_heap = is_max_heap;
    return heap;
}

void heap_push(heap_t* heap, long long value) {
    if (heap->size == heap->capacity) {
        heap->capacity *= 2;
        heap->data = (long long*)realloc(heap->data, heap->capacity * sizeof(long long));
    }
    int i = heap->size++;
    while (i > 0) {
        int j = (i - 1) / 2;
        if ((heap->is_max_heap && heap->data[j] >= value) ||
            (!heap->is_max_heap && heap->data[j] <= value)) {
            break;
        }
        heap->data[i] = heap->data[j];
        i = j;
    }
    heap->data[i] = value;
}

long long heap_pop(heap_t* heap) {
    long long ret = heap->data[0];
    long long value = heap->data[--heap->size];
    int i = 0;
    while (i * 2 + 1 < heap->size) {
        int j = i * 2 + 1;
        if (j + 1 < heap->size && ((heap->is_max_heap && heap->data[j] < heap->data[j + 1]) ||
            (!heap->is_max_heap && heap->data[j] > heap->data[j + 1]))) {
            j++;
        }
        if ((heap->is_max_heap && heap->data[j] <= value) ||
            (!heap->is_max_heap && heap->data[j] >= value)) {
            break;
        }
        heap->data[i] = heap->data[j];
        i = j;
    }
    heap->data[i] = value;
    return ret;
}

void heap_free(heap_t* heap) {
    free(heap->data);
    free(heap);
}

long long calc(heap_t* heap) {
    while (heap->size > 1) {
        long long a = heap_pop(heap);
        long long b = heap_pop(heap);
        heap_push(heap, a * b + 1);
    }
    return heap_pop(heap);
}

int main() {
    int n;
    printf("请输入数字的个数\n");
    scanf("%d", &n);
    heap_t* min_heap = heap_new(n, 0);
    heap_t* max_heap = heap_new(n, 1);
    printf("请输入%d个数\n",n);
    for (int i = 0; i < n; i++) {
        long long x;
        scanf("%lld", &x);
        heap_push(min_heap, x);
        heap_push(max_heap, x);
    }
    long long max = calc(min_heap);
    long long min = calc(max_heap);
    printf("%lld\n", max - min);
    heap_free(min_heap);
    heap_free(max_heap);
    return 0;
}
/*这个问题的原因可能是因为在处理大量数据时，int?类型可能会溢出。在 C 语言中，int?类型通常只能存储较少的整数。如果计算结果超出了这个范围，那么结果就会溢出，导致结果错误。
解决这个问题的一种方法是使用更大的数据类型，如?long long。long long?类型通常可以存储很大范围的整数。
关于算法复杂度，heap_push?和?heap_pop?的时间复杂度都是 O(log n)，因为在堆中插入和删除元素都需要对堆进行调整，最坏的情况下需要遍历堆的高度，堆的高度是 log n。calc?函数中包含一个循环，循环次数是堆的大小，每次循环中都调用了一次?heap_pop?和一次?heap_push，所以?calc?的时间复杂度是 O(n log n)。因此，整个程序的时间复杂度是 O(n log n)。
*/
