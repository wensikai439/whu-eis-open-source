
// TX01Dlg.h : 头文件
//

#pragma once
#include "resource.h"
#include "SerialPort.h"


// CTX01Dlg 对话框
class CTX01Dlg : public CDialogEx
{
// 构造
public:
	CTX01Dlg(CWnd* pParent = NULL);	// 标准构造函数

// 对话框数据
	enum { IDD = IDD_TX01_DIALOG };

	protected:
	virtual void DoDataExchange(CDataExchange* pDX);	// DDX/DDV 支持

//发送信息换行功能
	bool pReceiveChange = true;

// 实现
protected:
	HICON m_hIcon;

	// 生成的消息映射函数
	virtual BOOL OnInitDialog();
	afx_msg void OnPaint();
	afx_msg HCURSOR OnQueryDragIcon();
	DECLARE_MESSAGE_MAP()



public:
	void InitComboBox();
	afx_msg void OnBnClickedBtnCommcontral();
	afx_msg void OnBnClickedBtnSend();
	CButton m_delete;
	CString m_edit_recv;
	afx_msg void OnBnClickedDataDelete();
	CString m_EDIT_RECV;
	afx_msg void OnEnChangeEditSend();
};


