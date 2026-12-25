
// TCPnetDlg.h : 头文件
//

#if !defined(AFX_TCPNETKITDLG_H__9876F860_0DA3_42FB_A418_0D2087D93DEB__INCLUDED_)
#define AFX_TCPNETKITDLG_H__9876F860_0DA3_42FB_A418_0D2087D93DEB__INCLUDED_

#if _MSC_VER > 1000
#pragma once
#endif // _MSC_VER > 1000

#include "TCPSocket.h"


// CTCPnetDlg 对话框
class CTCPnetDlg : public CDialogEx
{
// 构造
public:
	CTCPnetDlg(CWnd* pParent = NULL);	// 标准构造函数

	//状态回调
	static void OnStatusChange(char *data, int length, DWORD userdata);
	//数据回调
	static void OnDataArrived(char *data, int length, DWORD userdata);

// 对话框数据
	enum { IDD = IDD_TCPNET_DIALOG };
	CEdit	m_ctrlEditClientLog;
	CEdit	m_ctrlEditServerLog;
	CListCtrl	m_ctrlListConnections;

    public:
	virtual BOOL PreTranslateMessage(MSG* pMsg);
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
	virtual void OnOK();
	virtual void OnCancel();
	afx_msg void OnDestroy();
	afx_msg void OnStartServer();//服务端：按钮 开始服务
	afx_msg void OnClearServerLog();//服务端：按钮 清空信息
	afx_msg void OnClickListConnections(NMHDR *pNMHDR, LRESULT *pResult);//服务端： list 已连接的客户端的列表
	afx_msg void OnServerDisconnet();//服务端：按钮 断开连接(可手动选择需要断开的客户端)
	afx_msg void OnClearServerSend();//服务端： 按钮 清空数据
	afx_msg void OnServerSend();//服务端： 按钮 发送数据
	afx_msg void OnConnect();//客户端: 按钮 连接
	afx_msg void OnClearClientLog();//客户端：按钮 清空信息
	afx_msg void OnClearSend();//客户端：按钮 清空数据
	afx_msg void OnClientSend();//客户端：按钮 发送数据
	afx_msg LONG OnStatusChangedMsg(WPARAM wParam, LPARAM lParam);
	afx_msg LONG OnDataArrivedMsg(WPARAM wParam, LPARAM lParam);

private:
	CTCPSocket* m_psockServer;
	CTCPSocket* m_psockClient;

	void AddMessage(LPCTSTR msg, int which);
	void UpdateList(LPCTSTR Ip, int No, int Operation);//list 已连接的客户端的列表的数据显示

	CString m_strLocalIP; //本机计算机IP
	CString m_strLocalName; //本机计算机名
	int m_nPortLocal;//服务端端口
	int m_nPortRemote;//客户端端口

	int m_nCurrentSelect;//当前连接的客户端
	CString m_strRemoteIP;//客户端IP

	BOOL m_bServerCreated;
	BOOL m_bClientConnected;

	int GetIpAddress(const CString &sHostName, CString &sIpAddress); //获取本机IP
	int GetLocalHostName(CString &sHostName); //获取本机计算机名


public:
	afx_msg void OnEnChangeEditPortLocal();
	afx_msg void OnEnChangeEditIpLocal();
};
#endif // !defined(AFX_TCPNETKITDLG_H__9876F860_0DA3_42FB_A418_0D2087D93DEB__INCLUDED_)