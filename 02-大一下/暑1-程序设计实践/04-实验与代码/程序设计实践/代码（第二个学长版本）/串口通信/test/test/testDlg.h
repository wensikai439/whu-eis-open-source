
// testDlg.h: 头文件
//

#pragma once


// CtestDlg 对话框
class CtestDlg : public CDialogEx
{
// 构造
public:
	CtestDlg(CWnd* pParent = nullptr);	// 标准构造函数

// 对话框数据
#ifdef AFX_DESIGN_TIME
	enum { IDD = IDD_TEST_DIALOG };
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
	CStatic m_pic;
	afx_msg void OnBnClickedButton1();
	CListBox m_port;
	BOOL m_radio1;
	int m_radio2;
	afx_msg void OnBnClickedshown();
	afx_msg void OnBnClickedhide();
	afx_msg void OnBnClickedCheck5();
	CButton m_option1;
	CButton m_option2;
	CButton m_option3;
	afx_msg void OnBnClickedoption1();
	afx_msg void OnBnClickedoption2();
	afx_msg void OnBnClickedoption3();
	CListBox m_port2;
	afx_msg void OnStnClickedpicture();
};
