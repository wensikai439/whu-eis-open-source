// timer.cpp: 实现文件
//

#include "pch.h"
#include "testing.h"
#include "afxdialogex.h"
#include "timer.h"


// timer 对话框

IMPLEMENT_DYNAMIC(timer, CDialogEx)

timer::timer(CWnd* pParent /*=nullptr*/)
	: CDialogEx(IDD_TESTING_DIALOG, pParent)
{

}

timer::~timer()
{
}

void timer::DoDataExchange(CDataExchange* pDX)
{
	CDialogEx::DoDataExchange(pDX);
}


BEGIN_MESSAGE_MAP(timer, CDialogEx)
END_MESSAGE_MAP()


// timer 消息处理程序
