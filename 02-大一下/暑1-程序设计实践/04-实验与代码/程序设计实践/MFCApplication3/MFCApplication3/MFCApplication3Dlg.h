
// MFCApplication3Dlg.h: 头文件
//

#pragma once
#include"Resource.h"
#include "CMFClient.h"
#include <vector>
#include<string>
#include<iostream>
using namespace std;

// CMFCApplication3Dlg 对话框
class CMFCApplication3Dlg : public CDialogEx
{
// 构造
public:
	CMFCApplication3Dlg(CWnd* pParent = nullptr);	// 标准构造函数
	bool m_connect = false;
	CMFClient sock;

// 对话框数据
#ifdef AFX_DESIGN_TIME
	enum { IDD = IDD_MFCAPPLICATION3_DIALOG };
#endif

	protected:
	virtual void DoDataExchange(CDataExchange* pDX);	// DDX/DDV 支持


// 实现
protected:
	HICON m_hIcon;

	// 生成的消息映射函数
	virtual BOOL OnInitDialog();
	afx_msg void OnSysCommand(UINT nID, LPARAM lParam);
	afx_msg void OnPaint();
	afx_msg HCURSOR OnQueryDragIcon();
	DECLARE_MESSAGE_MAP()
public:
	afx_msg void OnBnClickedBtconnect();
	afx_msg void OnBnClickedBtsend();
	CString m_datasend;
	CEdit m_event;
	void Event(CString str);
	
	void DisplayAllMessages();
	
	afx_msg void OnEnChangeReceive();
	afx_msg void OnEnChangeEdit1();
};
