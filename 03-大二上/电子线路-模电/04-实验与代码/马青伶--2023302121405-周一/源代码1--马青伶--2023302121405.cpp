#include <stdio.h>
#include <stdlib.h>
#include <stack>

typedef struct BTNode {
    char data;
    struct BTNode* left, * right;
} BTNode;

BTNode* newNode(char data) {
    BTNode* node = (BTNode*)malloc(sizeof(BTNode));
    node->data = data;
    node->left = node->right = NULL;
    return node;
}

void HTraverse(BTNode* root) {
    std::stack<BTNode*> stack;
    BTNode* current = root;
    BTNode* lastVisit = NULL;
    while (current != NULL || !stack.empty()) {
        while (current != NULL) {
            stack.push(current);
            current = current->left;
        }
        current = stack.top();
        if (current->right == NULL || current->right == lastVisit) {
            printf("%c ", current->data);
            stack.pop();
            lastVisit = current;
            current = NULL;
        }
        else {
            current = current->right;
        }
    }
}

void freeTree(BTNode* root) {
    if (root != NULL) {
        freeTree(root->left);
        freeTree(root->right);
        free(root);
    }
}

void makeTree(BTNode*& root) {
    root = newNode('D');
    root->left = newNode('A');
    root->right = newNode('G');
    root->left->left = newNode('B');
    root->left->right = newNode('F');
    root->left->left->left = newNode('E');
    root->right->left = newNode('K');
    root->right->left->left = newNode('H');
    root->right->left->right = newNode('J');
    root->right->left->left->left = newNode('C');
    root->right->left->left->right = newNode('I');
}

int main() {
    BTNode* root;
    makeTree(root);
    HTraverse(root);
    printf("\n");
    freeTree(root);
    return 0;
}
