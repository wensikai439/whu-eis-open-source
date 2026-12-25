
// TX01.h : PROJECT_NAME 应用程序的主头文件
//

#pragma once


#ifndef __AFXWIN_H__
	#error "在包含此文件之前包含“stdafx.h”以生成 PCH 文件"
#endif

#include "resource.h"		// 主符号
#include "SerialPort.h"

// CTX01App: 
// 有关此类的实现，请参阅 TX01.cpp
//

class CTX01App : public CWinApp
{
public:
	CTX01App();

// 重写
public:
	virtual BOOL InitInstance();

// 实现

	DECLARE_MESSAGE_MAP()
};

extern CTX01App theApp;
extern CSerialPort gSerialPort;