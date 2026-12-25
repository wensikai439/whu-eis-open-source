
// 串口通信.h: PROJECT_NAME 应用程序的主头文件
//

#pragma once

#ifndef __AFXWIN_H__
	#error "在包含此文件之前包含 'pch.h' 以生成 PCH"
#endif

#include "resource.h"		// 主符号


// C串口通信App:
// 有关此类的实现，请参阅 串口通信.cpp
//

class C串口通信App : public CWinApp
{
public:
	C串口通信App();

// 重写
public:
	virtual BOOL InitInstance();

// 实现

	DECLARE_MESSAGE_MAP()
};

extern C串口通信App theApp;
