#pragma once
#include "afxdialogex.h"


// timer 对话框

class timer : public CDialogEx
{
	DECLARE_DYNAMIC(timer)

public:
	timer(CWnd* pParent = nullptr);   // 标准构造函数
	virtual ~timer();

// 对话框数据
#ifdef AFX_DESIGN_TIME
	enum { IDD = IDD_timer1 };
#endif

protected:
	virtual void DoDataExchange(CDataExchange* pDX);    // DDX/DDV 支持

	DECLARE_MESSAGE_MAP()
public:
	afx_msg void OnBnClickedButton3();
	afx_msg void OnBnClickeddelete();
};
