// timer.cpp: 实现文件
//

#include "pch.h"
#include "test.h"
#include "afxdialogex.h"
#include "timer.h"


// timer 对话框

IMPLEMENT_DYNAMIC(timer, CDialogEx)

timer::timer(CWnd* pParent /*=nullptr*/)
	: CDialogEx(IDD_timer1, pParent)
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
	ON_BN_CLICKED(IDC_delete, &timer::OnBnClickedButton3)
	ON_BN_CLICKED(IDC_delete, &timer::OnBnClickeddelete)
END_MESSAGE_MAP()


// timer 消息处理程序


void timer::OnBnClickedButton3()
{
	// TODO: 在此添加控件通知处理程序代码
}


void timer::OnBnClickeddelete()
{
	// TODO: 在此添加控件通知处理程序代码
}
