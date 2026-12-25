#include "stdafx.h"
#include "TCPSocket.h"
#include "TCPnet.h"

#ifdef _DEBUG
#undef THIS_FILE
static char THIS_FILE[] = __FILE__;
#define new DEBUG_NEW
#endif

CTCPSocket::CTCPSocket(int nType)
{
	m_nType = nType;
	m_sSocket = NULL;
	m_bAvailable = Initwinsock();
	m_bCreated = FALSE;
	m_bAuto = FALSE;
	m_dwUserData = 0;
	error = 0;

	m_nPort = -1;
	m_hServerThread = NULL;
	for (int i = 0; i<MAX_CONNECTION; i++)
	{
		m_hServerDataThread[i] = NULL;
		m_sServer[i] = NULL;
		ZeroMemory(m_cIp[i], 16);
		m_bConnected[i] = FALSE;
	}
	m_nConnections = 0;
	m_nCurrent = 0;
	m_lpServerStatusProc = NULL;
	m_lpServerDataArriveProc = NULL;

	m_hClientThread = NULL;
	m_lpClientDataArriveProc = NULL;
	m_lpClientStatusProc = NULL;
}


CTCPSocket::~CTCPSocket()
{
	Close();
}

int CTCPSocket::GetError()
{
	return error;
}

SOCKET CTCPSocket::GetSocket()
{
	return m_sSocket;
}

int CTCPSocket::GetType()
{
	return m_nType;
}

BOOL CTCPSocket::IsConnected(SOCKET s)
{
	int nRet = 0;
	struct fd_set Fd_Recv;
	struct timeval Time_Recv;

	memset(&Fd_Recv, 0, sizeof(struct fd_set));
	FD_CLR(s, &Fd_Recv);
	FD_SET(s, &Fd_Recv);
	Time_Recv.tv_sec = 0;
	Time_Recv.tv_usec = 0;

	nRet = select(s, &Fd_Recv, NULL, NULL, &Time_Recv);

	return (nRet == 0);
}


//创建服务器套接字
BOOL CTCPSocket::CreateServer(int nPort, int backlog)
{
	m_bAvailable = Initwinsock();
	if (!m_bAvailable)//检查初始化成功与否
	{
		return FALSE;
	}
	if (m_nType != TCP_SOCKET_SERVER)
	{
		return FALSE;
	}
	if (m_bCreated)
	{
		return FALSE;
	}

	struct sockaddr_in local;

	m_sSocket = socket(AF_INET, SOCK_STREAM, IPPROTO_IP);
	if (m_sSocket == SOCKET_ERROR)
	{
		error = WSAGetLastError();
		return FALSE;
	}

	local.sin_addr.s_addr = htonl(INADDR_ANY);
	local.sin_family = AF_INET;
	local.sin_port = htons(nPort);

	if (bind(m_sSocket, (struct sockaddr*)&local, sizeof(local)) == SOCKET_ERROR)
	{
		error = WSAGetLastError();
		closesocket(m_sSocket);
		return FALSE;
	}

	if (listen(m_sSocket, backlog) != 0)
	{
		error = WSAGetLastError();
		closesocket(m_sSocket);
		return FALSE;
	}

	m_nPort = nPort;
	m_bCreated = TRUE;

	return TRUE;
}

BOOL CTCPSocket::StartServer(LPStatusProc proc1, LPDataArriveProc proc2, DWORD userdata)//启动服务器
{
	if (!m_bAvailable)
	{
		return FALSE;
	}
	if (m_nType != TCP_SOCKET_SERVER)
	{
		return FALSE;
	}
	if (!m_bCreated)
	{
		return FALSE;
	}
	if (m_bAuto)
	{
		return FALSE;
	}

	m_lpServerStatusProc = proc1;
	m_lpServerDataArriveProc = proc2;
	m_dwUserData = userdata;

	DWORD dwThreadId;

	m_bAuto = TRUE;
	m_hServerThread = CreateThread(NULL, 0, ServerThread, this, 0, &dwThreadId);

	if (m_hServerThread == NULL)
	{
		m_bAuto = FALSE;
		error = WSAGetLastError();
		return FALSE;
	}

	return TRUE;
}

BOOL CTCPSocket::StopServer()//停止服务器
{
	if (!m_bAvailable)
	{
		return FALSE;
	}
	if (m_nType != TCP_SOCKET_SERVER)
	{
		return FALSE;
	}
	if (!m_bCreated)
	{
		return FALSE;
	}
	if (!m_bAuto)
	{
		return FALSE;
	}

	DWORD exitcode;
	m_bAuto = FALSE;
	//停止监听线程
	WaitForSingleObject(m_hServerThread, 500);
	if (!GetExitCodeThread(m_hServerThread, &exitcode))
	{
		TerminateThread(m_hServerThread, exitcode);
	}
	CloseHandle(m_hServerThread);
	m_hServerThread = NULL;
	shutdown(m_sSocket, SD_RECEIVE);
	closesocket(m_sSocket);
	m_sSocket = NULL;

	//停止所有收发数据线程
	int i;

	for (i = 0; i<MAX_CONNECTION; i++)
	{
		if (m_bConnected[i])
		{
			m_bConnected[i] = FALSE;
			WaitForSingleObject(m_hServerDataThread[i], 50);
			if (!GetExitCodeThread(m_hServerDataThread[i], &exitcode))
			{
				TerminateThread(m_hServerDataThread[i], exitcode);
			}
			shutdown(m_sServer[i], SD_RECEIVE);
			closesocket(m_sServer[i]);
			m_sServer[i] = NULL;
			CloseHandle(m_hServerDataThread[i]);
			m_hServerDataThread[i] = NULL;
		}
	}
	m_nConnections = 0;

	return TRUE;
}

SOCKET CTCPSocket::Listen(char* ClientIP)//监听功能
{
	if (!m_bAvailable)
	{
		return -1;
	}
	if (m_nType != TCP_SOCKET_SERVER)
	{
		return -1;
	}
	if (!m_bCreated)
	{
		return -1;
	}

	SOCKET sClient;//接受客户端连接
	int iAddrSize;
	struct sockaddr_in addr;

	iAddrSize = sizeof(addr);

	sClient = accept(m_sSocket, (struct sockaddr*)&addr, &iAddrSize);

	if (sClient == SOCKET_ERROR)
	{
		error = WSAGetLastError();
		closesocket(sClient);
		return SOCKET_ERROR;
	}

	if (ClientIP != NULL)//获取客户IP
	{
		sprintf(ClientIP, "%3d.%3d.%3d.%3d", addr.sin_addr.S_un.S_un_b.s_b1, addr.sin_addr.S_un.S_un_b.s_b2, addr.sin_addr.S_un.S_un_b.s_b3, addr.sin_addr.S_un.S_un_b.s_b4);
	}

	return sClient;
}

int CTCPSocket::ReceiveServer(int nNo, char* data, int length, int timeout)
{
	// 如果未连接，则返回错误码-2
	if (!m_bConnected[nNo])
	{
		return -2;
	}

	HANDLE hThread;
	DWORD dwThreadId;

	// 定义超时控制参数结构体
	TimeOutParameter TimeOut;

	// 初始化超时控制参数
	TimeOut.bExit = FALSE;  // 线程退出标志置为假
	TimeOut.bFinished = FALSE;  // 线程完成标志置为假
	TimeOut.EndTime = timeout;  // 设置超时时间
	TimeOut.nNo = nNo;  // 设置连接号
	TimeOut.pbConnected = &(m_bConnected[nNo]);  // 设置连接状态指针
	TimeOut.phDataThread = &(m_hServerDataThread[nNo]);  // 设置数据线程句柄指针
	TimeOut.pnConnections = &m_nConnections;  // 设置连接数指针
	TimeOut.s = m_sServer[nNo];  // 设置服务器套接字

	// 创建超时控制线程
	hThread = CreateThread(NULL, 0, TimeOutControl, (LPVOID)&TimeOut, 0, &dwThreadId);

	// 如果创建线程失败，则返回错误码-3
	if (hThread == NULL)
	{
		return -3;
	}

	// 接收数据
	int nRet = recv(m_sServer[nNo], data, length, 0);
	if (nRet == SOCKET_ERROR)
	{
		error = WSAGetLastError();  // 获取错误码
	}

	// 设置超时控制标志为已完成
	TimeOut.bFinished = TRUE;

	// 等待超时控制线程退出
	while (!TimeOut.bExit)
	{
		Sleep(1);  // 等待1毫秒
	}

	return nRet;  // 返回接收结果
}

int CTCPSocket::SendServer(int nNo, char* data, int length)
{
	// 如果未连接，则返回错误码-2
	if (!m_bConnected[nNo])
	{
		return -2;
	}

	// 发送数据
	int nRet = send(m_sServer[nNo], data, length, 0);
	if (nRet == SOCKET_ERROR)
	{
		error = WSAGetLastError();  // 获取错误码
	}

	return nRet;  // 返回发送结果
}

void CTCPSocket::Disconnect(int nNo)
{
	if (!m_bConnected[nNo])
	{
		return;
	}

	//断开服务器上第nNo个连接
	DWORD exitcode;
	m_bConnected[nNo] = FALSE;
	WaitForSingleObject(m_hServerDataThread[nNo], 50);
	if (!GetExitCodeThread(m_hServerDataThread[nNo], &exitcode))
	{
		TerminateThread(m_hServerDataThread[nNo], exitcode);
	}
	shutdown(m_sServer[nNo], SD_RECEIVE);
	closesocket(m_sServer[nNo]);
	m_sServer[nNo] = NULL;
	CloseHandle(m_hServerDataThread[nNo]);
	m_hServerDataThread[nNo] = NULL;
	m_nConnections--;

}

BOOL CTCPSocket::Connect(LPCTSTR pstrHost, int nPort)
{
	m_bAvailable = Initwinsock();
	if (!m_bAvailable)
	{
		return FALSE;
	}
	if (m_nType == TCP_SOCKET_SERVER)
	{
		return FALSE;
	}
	if (m_bCreated)
	{
		return FALSE;
	}

	LPHOSTENT lpHost;
	struct sockaddr_in server;

	//查找主机
	lpHost = gethostbyname(pstrHost);
	if (lpHost == NULL)
	{
		return FALSE;
	}

	// 初始化服务器地址结构 sockaddr_in
	server.sin_family = AF_INET;  // 指定地址族为IPv4
	server.sin_addr.s_addr = *((u_long FAR*)(lpHost->h_addr));  // 设置服务器IP地址
	server.sin_port = htons(nPort);  // 设置服务器端口号，并将主机字节顺序转换为网络字节顺序

	// 创建套接字
	m_sSocket = socket(AF_INET, SOCK_STREAM, 0);  // 创建TCP套接字
	if (m_sSocket == INVALID_SOCKET)
	{
		error = WSAGetLastError();  // 获取套接字创建失败的错误码
		return FALSE;  // 如果创建套接字失败，返回失败
	}

	// 连接到服务器
	if (connect(m_sSocket, (LPSOCKADDR)&server, sizeof(SOCKADDR)) == SOCKET_ERROR)
	{
		error = WSAGetLastError();  // 获取连接错误的错误码
		closesocket(m_sSocket);  // 关闭套接字
		m_sSocket = NULL;
		return FALSE;  // 如果连接失败，返回失败
	}

	// 连接成功
	m_bCreated = TRUE;  // 设置套接字已创建标志为真
	return TRUE;  // 返回连接成功
}

BOOL CTCPSocket::StartReceiving(LPStatusProc proc1, LPDataArriveProc proc2, DWORD userdata)//k开始接收
{
	if (!m_bAvailable)
	{
		return FALSE;
	}
	if (m_nType == TCP_SOCKET_SERVER)
	{
		return FALSE;
	}
	if (!m_bCreated)
	{
		return FALSE;
	}
	if (m_bAuto)
	{
		return FALSE;
	}

	//开始自动接收
	m_lpClientStatusProc = proc1;
	m_lpClientDataArriveProc = proc2;
	m_dwUserData = userdata;
	m_bAuto = TRUE;

	DWORD dwThreadId;

	m_hServerThread = CreateThread(NULL, 0, ClientThread, this, 0, &dwThreadId);

	if (m_hServerThread == NULL)
	{
		m_bAuto = FALSE;
		error = WSAGetLastError();//返回错误值
		return FALSE;
	}

	return TRUE;
}

BOOL CTCPSocket::StopReceiving()//停止接收
{
	if (!m_bAvailable)
	{
		return FALSE;
	}
	if (m_nType == TCP_SOCKET_SERVER)
	{
		return FALSE;
	}
	if (!m_bCreated)
	{
		return FALSE;
	}
	if (!m_bAuto)
	{
		return FALSE;
	}

	DWORD exitcode;
	m_bAuto = FALSE;  // 设置自动模式为假
	//停止接收线程
	WaitForSingleObject(m_hClientThread, 500);  // 等待接收线程最多500毫秒
	if (!GetExitCodeThread(m_hClientThread, &exitcode))
	{
		TerminateThread(m_hClientThread, exitcode);  // 获取线程退出码失败时，强制终止线程
	}
	CloseHandle(m_hClientThread);  // 关闭线程句柄
	m_hClientThread = NULL;  // 将线程句柄置空

	return false;
}

int CTCPSocket::ReceiveClient(char* data, int length, int timeout)//接收客户端发送的信息
{
	if (m_nType == TCP_SOCKET_SERVER)// 如果是服务器类型，返回错误码-3
	{
		return -3;
	}
	if (!m_bCreated)// 如果套接字未被创建，返回错误码-2
	{
		return -2;
	}

	HANDLE hThread;
	DWORD dwThreadId;

	TimeOutParameter TimeOut;

	TimeOut.bExit = FALSE;
	TimeOut.bFinished = FALSE;
	TimeOut.EndTime = timeout;
	TimeOut.nNo = -1;
	TimeOut.pbConnected = &(m_bAuto);
	TimeOut.phDataThread = &(m_hClientThread);
	TimeOut.pnConnections = &(m_bCreated);
	TimeOut.s = m_sSocket;

	hThread = CreateThread(NULL, 0, TimeOutControl, (LPVOID)&TimeOut, 0, &dwThreadId);

	if (hThread == NULL)
	{
		return -3; // 创建线程失败，返回错误码-3
	}

	int nRet = recv(m_sSocket, data, length, 0); // 接收数据
	if (nRet == SOCKET_ERROR)
	{
		error = WSAGetLastError(); // 获取错误码
	}
	TimeOut.bFinished = TRUE;

	while (!TimeOut.bExit)
	{
		Sleep(1); // 等待线程退出
	}

	return nRet; // 返回接收到的数据长度或错误码
}

int CTCPSocket::SendClient(char* data, int length)//向客户端发送数据
{
	if (m_nType == TCP_SOCKET_SERVER) // 如果是服务器类型，返回错误码-3
	{
		return -3;
	}
	if (!m_bCreated) // 如果套接字未被创建，返回错误码-2
	{
		return -2;
	}

	int nRet = send(m_sSocket, data, length, 0); // 发送数据
	if (nRet == SOCKET_ERROR)
	{
		error = WSAGetLastError(); // 获取错误码
	}

	return nRet; // 返回发送的数据长度或错误码
}

void CTCPSocket::Close()
{
	if (m_nType == TCP_SOCKET_SERVER)
	{
		StopServer();
		m_bCreated = FALSE;
	}
	else
	{
		StopReceiving();
		shutdown(m_sSocket, SD_RECEIVE);
		closesocket(m_sSocket);
		m_sSocket = NULL;
		m_bCreated = FALSE;
	}
	WSACleanup();
}

/////////////////////////////////////////////////////////////////////////////
//Protected Functions

BOOL CTCPSocket::Initwinsock()
{
	WORD wVersionRequested;
	WSADATA wsaData;

	wVersionRequested = MAKEWORD(2, 2);

	if (WSAStartup(wVersionRequested, &wsaData) == 0)
	{
		return TRUE;
	}
	else
	{
		WSACleanup();
		return FALSE;
	}
}

BOOL CTCPSocket::NewConnect(int nNo)
{
	//建立一个接收数据的线程
	m_bConnected[nNo] = TRUE;
	m_hServerDataThread[nNo] = CreateThread(NULL, 0, DataThread, this, 0, NULL);
	if (m_hServerDataThread == NULL)
	{
		m_bConnected[nNo] = FALSE;
		closesocket(m_sServer[nNo]);
		return FALSE;
	}
	m_nConnections++;

	return TRUE;
}

DWORD WINAPI CTCPSocket::ServerThread(LPVOID lpParameter)//服务端通信
{
	CTCPSocket* m_pTCP = (CTCPSocket*)lpParameter; // 将参数转换为CTCPSocket指针

	SOCKET sClient;
	int iAddrSize;
	struct sockaddr_in addr;
	int i;

	iAddrSize = sizeof(addr);

	// 不断监听连接
	while (m_pTCP->m_bAuto)
	{
		sClient = accept(m_pTCP->m_sSocket, (struct sockaddr*)&addr, &iAddrSize); // 接受客户端连接
		if (sClient == SOCKET_ERROR)
		{
			continue; // 如果接受连接出错，继续监听
		}
		// 判断是否达到最大连接数
		if (m_pTCP->m_nConnections >= MAX_CONNECTION)
		{
			closesocket(sClient); // 关闭套接字
			continue;
		}

		// 寻找空闲的连接位置
		for (i = 0; i < MAX_CONNECTION; i++)
		{
			if (!(m_pTCP->m_bConnected[i]))
			{
				break;
			}
		}
		sprintf(m_pTCP->m_cIp[i], "%3d.%3d.%3d.%3d", addr.sin_addr.S_un.S_un_b.s_b1, addr.sin_addr.S_un.S_un_b.s_b2, addr.sin_addr.S_un.S_un_b.s_b3, addr.sin_addr.S_un.S_un_b.s_b4);
		TRACE("%s已经连接! 序号%d\n", m_pTCP->m_cIp[i], i); // 输出连接信息

		// 回调处理
		if (m_pTCP->m_lpServerStatusProc != NULL)
		{
			char* inf;
			inf = new char[22];
			sprintf(inf, "S%sC%3d", m_pTCP->m_cIp[i], i);
			m_pTCP->m_lpServerStatusProc(inf, 22, m_pTCP->m_dwUserData); // 调用回调函数处理连接信息
			delete inf;
		}

		m_pTCP->m_sServer[i] = sClient; // 将客户端套接字存储起来
		m_pTCP->m_nCurrent = i; // 更新当前连接序号
		m_pTCP->NewConnect(i); // 处理新连接
	}

	return 0;
}

DWORD WINAPI CTCPSocket::DataThread(LPVOID lpParameter)
{
	CTCPSocket* m_pTCP = (CTCPSocket*)lpParameter;
	int MyNumber = m_pTCP->m_nCurrent;

	int nRet;
	char buf[512];

	timeval tv = { 0,5000 };
	fd_set fs;

	//不断接收每个已经连接的客户的数据
	while (m_pTCP->m_bConnected[MyNumber])
	{
		FD_ZERO(&fs);
		FD_SET(m_pTCP->m_sServer[MyNumber], &fs);
		if (select(1, &fs, NULL, NULL, &tv) == 1)
		{
			nRet = recv(m_pTCP->m_sServer[MyNumber], buf, 512, 0);

			if (nRet == SOCKET_ERROR)
			{
				//出错断开(例如客户端执行了超时操作导致自己断开)
				m_pTCP->error = WSAGetLastError();
				closesocket(m_pTCP->m_sServer[MyNumber]);
				m_pTCP->m_bConnected[MyNumber] = FALSE;
				m_pTCP->m_nConnections--;
				TRACE("%s出错断开! 序号%d\n", m_pTCP->m_cIp[MyNumber], MyNumber);

				//回调处理
				if (m_pTCP->m_lpServerStatusProc != NULL)
				{
					char* inf;
					inf = new char[22];
					sprintf(inf, "S%sD%3d", m_pTCP->m_cIp[MyNumber], MyNumber);
					m_pTCP->m_lpServerStatusProc(inf, 22, m_pTCP->m_dwUserData);
					delete inf;
				}

				break;
			}

			if (nRet>0)
			{
				//收到新的数据
				TRACE("收到%s数据%d字节! 序号%d\n", m_pTCP->m_cIp[MyNumber], nRet, MyNumber);

				//数据回调处理
				if (m_pTCP->m_lpServerDataArriveProc != NULL)
				{
					char* inf;
					inf = new char[nRet + 21];
					sprintf(inf, "S%s%3d", m_pTCP->m_cIp[MyNumber], MyNumber);
					memcpy(inf + 21, buf, nRet);
					m_pTCP->m_lpServerDataArriveProc(inf, nRet + 21, m_pTCP->m_dwUserData);
					delete inf;
				}

				continue;
			}

			if (nRet == 0)
			{
				//客户断开
				TRACE("%s正常断开! 序号%d\n", m_pTCP->m_cIp[MyNumber], MyNumber);

				//回调处理
				if (m_pTCP->m_lpServerStatusProc != NULL)
				{
					char* inf;
					inf = new char[22];
					sprintf(inf, "S%sD%3d", m_pTCP->m_cIp[MyNumber], MyNumber);
					m_pTCP->m_lpServerStatusProc(inf, 22, m_pTCP->m_dwUserData);
					delete inf;
				}

				closesocket(m_pTCP->m_sServer[MyNumber]);
				m_pTCP->m_bConnected[MyNumber] = FALSE;
				m_pTCP->m_nConnections--;
				break;
			}
		}
	}

	return 0;
}

DWORD WINAPI CTCPSocket::ClientThread(LPVOID lpParameter)//持续接收服务器发送的数据
{
	CTCPSocket* m_pTCP = (CTCPSocket*)lpParameter; // 获取传入的CTCPSocket指针

	int nRet;
	char buf[256]; // 接收数据的缓冲区

	timeval tv = { 0,5000 }; // 设置超时时间为5秒
	fd_set fs;

	// 不断接收服务器发来数据
	while (m_pTCP->m_bAuto)
	{
		FD_ZERO(&fs);
		FD_SET(m_pTCP->m_sSocket, &fs);
		if (select(1, &fs, NULL, NULL, &tv) == 1) // 使用select函数检查套接字是否有数据可读
		{
			nRet = recv(m_pTCP->m_sSocket, buf, 256, 0); // 接收数据

			if (nRet == SOCKET_ERROR)
			{
				// 出错断开(例如服务器关闭)
				m_pTCP->error = WSAGetLastError();
				closesocket(m_pTCP->m_sSocket);
				m_pTCP->m_bAuto = FALSE;
				TRACE("客户端出错断开! \n");

				// 回调处理
				if (m_pTCP->m_lpClientStatusProc != NULL)
				{
					char* inf;
					inf = new char[22];
					inf[0] = 'C';
					inf[1] = 'D';
					m_pTCP->m_lpClientStatusProc(inf, 22, m_pTCP->m_dwUserData);
					delete inf;
				}

				break;
			}

			if (nRet > 0)
			{
				// 收到新的数据
				TRACE("客户端收到数据%d字节! \n", nRet);

				// 数据回调处理
				if (m_pTCP->m_lpClientDataArriveProc != NULL)
				{
					char* inf;
					inf = new char[nRet + 1];
					inf[0] = 'C';
					memcpy(inf + 1, buf, nRet);
					m_pTCP->m_lpClientDataArriveProc(inf, nRet + 1, m_pTCP->m_dwUserData);
					delete inf;
				}

				continue;
			}

			if (nRet == 0)
			{
				// 服务器正常断开
				TRACE("客户端正常断开! \n");

				// 回调处理
				if (m_pTCP->m_lpClientStatusProc != NULL)
				{
					char* inf;
					inf = new char[22];
					inf[0] = 'C';
					inf[1] = 'D';
					m_pTCP->m_lpClientStatusProc(inf, 22, m_pTCP->m_dwUserData);
					delete inf;
				}
				closesocket(m_pTCP->m_sSocket);
				m_pTCP->m_bAuto = FALSE;

				break;
			}
		}
	}
	return 0;
}


DWORD WINAPI CTCPSocket::TimeOutControl(LPVOID lpParameter)//超时标志
{
	TimeOutParameter* m_pTimeOut = (TimeOutParameter*)lpParameter;

	time_t starttime, endtime;
	BOOL bTimeOut = FALSE;

	starttime = time(NULL);
	while (!bTimeOut)
	{
		if (m_pTimeOut->bFinished)
		{
			m_pTimeOut->bExit = TRUE;
			return 1;
		}
		Sleep(1);
		endtime = time(NULL);
		if ((endtime - starttime)>m_pTimeOut->EndTime)
		{
			//超时
			bTimeOut = TRUE;
		}
	}

	//断开对应连接
	DWORD exitcode;
	if (m_pTimeOut->bFinished)
	{
		return 1;
	}
	if (m_pTimeOut->s != NULL)
	{
		if (m_pTimeOut->nNo >= 0)
		{
			//服务器socket
			//停止该接收线程
			*(m_pTimeOut->pbConnected) = FALSE;
			WaitForSingleObject(*(m_pTimeOut->phDataThread), 50);
			if (!GetExitCodeThread(*(m_pTimeOut->phDataThread), &exitcode))
			{
				TerminateThread(*(m_pTimeOut->phDataThread), exitcode);
			}
			shutdown(m_pTimeOut->s, SD_RECEIVE);
			closesocket(m_pTimeOut->s);
			m_pTimeOut->s = NULL;
			CloseHandle(*(m_pTimeOut->phDataThread));
			*(m_pTimeOut->phDataThread) = NULL;
			*(m_pTimeOut->pnConnections)--;

		}
		else
		{
			//停止客户端接收线程
			if (*(m_pTimeOut->pbConnected))
			{
				*(m_pTimeOut->pbConnected) = FALSE;
				WaitForSingleObject(*(m_pTimeOut->phDataThread), 50);
				if (!GetExitCodeThread(*(m_pTimeOut->phDataThread), &exitcode))
				{
					TerminateThread(*(m_pTimeOut->phDataThread), exitcode);
				}
			}
			shutdown(m_pTimeOut->s, SD_RECEIVE);
			closesocket(m_pTimeOut->s);
			m_pTimeOut->s = NULL;
			CloseHandle(*(m_pTimeOut->phDataThread));
			*(m_pTimeOut->phDataThread) = NULL;
			*(m_pTimeOut->pnConnections) = FALSE;
		}
	}

	m_pTimeOut->bExit = TRUE;
	return 0;
}
