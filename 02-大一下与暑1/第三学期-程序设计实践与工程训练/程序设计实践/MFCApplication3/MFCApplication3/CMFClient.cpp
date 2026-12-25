#include "pch.h"
#include "CMFClient.h"
#include "MFCApplication3Dlg.h"
#include"MFCApplication3.h"
#include"Resource.h"
#include <vector>
#include <string>
#include<fstream>
#include <iostream>
using namespace std;

void CMFClient::OnReceive(int nErrorCode)//添加派生类，虚函数，用来接收
{
	// TODO: 在此添加专用代码和/或调用基类
	char* pData = NULL;
	pData = new char[1024];
	memset(pData, 0, sizeof(char) * 1024);
	CString str;
	Receive(pData, 1024);
	str = pData;

	((CMFCApplication3Dlg*)theApp.GetMainWnd())->SetDlgItemTextW(IDC_RECEIVE, str);

	std::ofstream file("savefor.txt");
	if (!file.is_open())
	{
		AfxMessageBox(_T("文件写入失败"));
	}
	str += "\r\n";
	((CMFCApplication3Dlg*)theApp.GetMainWnd())->m_event.SetSel(-1, -1);
	((CMFCApplication3Dlg*)theApp.GetMainWnd())->m_event.ReplaceSel(_T("接受："));
	((CMFCApplication3Dlg*)theApp.GetMainWnd())->m_event.ReplaceSel(str);
	TCHAR buff[4096];
	file << str<< std::endl;
	delete pData;
	pData = NULL;
	CSocket::OnReceive(nErrorCode);

}