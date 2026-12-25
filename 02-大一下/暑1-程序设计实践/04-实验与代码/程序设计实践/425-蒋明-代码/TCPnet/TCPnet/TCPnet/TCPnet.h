
// TCPnet.h : PROJECT_NAME 应用程序的主头文件
//

#if !defined(AFX_TCPNETKIT_H__68F6624A_84BF_4FD2_8E63_53F9FCA7852C__INCLUDED_)
#define AFX_TCPNETKIT_H__68F6624A_84BF_4FD2_8E63_53F9FCA7852C__INCLUDED_

#if _MSC_VER > 1000
#pragma once
#endif // _MSC_VER > 1000

#ifndef __AFXWIN_H__
	#error "在包含此文件之前包含“stdafx.h”以生成 PCH 文件"
#endif

#include "resource.h"		// 主符号


// CTCPnetApp: 
// 有关此类的实现，请参阅 TCPnet.cpp
//

class CTCPnetApp : public CWinApp
{
public:
	CTCPnetApp();

// 重写
public:
	virtual BOOL InitInstance();

// 实现

	DECLARE_MESSAGE_MAP()
};

extern CTCPnetApp theApp;
#endif// !defined(AFX_TCPNETKIT_H__68F6624A_84BF_4FD2_8E63_53F9FCA7852C__INCLUDED_)  跟第一个if对应