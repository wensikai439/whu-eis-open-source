
// TCPnetDlg.cpp : 实现文件
//

#include "stdafx.h"
#include "TCPnet.h"
#include "TCPnetDlg.h"
#include "afxdialogex.h"

#ifdef _DEBUG
#define new DEBUG_NEW
#undef THIS_FILE
static char THIS_FILE[] = __FILE__;
#endif


// 用于应用程序“关于”菜单项的 CAboutDlg 对话框

class CAboutDlg : public CDialogEx
{
public:
	CAboutDlg();

// 对话框数据
#ifdef AFX_DESIGN_TIME
	enum { IDD = IDD_ABOUTBOX };
#endif

	protected:
	virtual void DoDataExchange(CDataExchange* pDX);    // DDX/DDV 支持

// 实现
protected:
	DECLARE_MESSAGE_MAP()
};

CAboutDlg::CAboutDlg() : CDialogEx(IDD_ABOUTBOX)
{
}

void CAboutDlg::DoDataExchange(CDataExchange* pDX)
{
	CDialogEx::DoDataExchange(pDX);
}

BEGIN_MESSAGE_MAP(CAboutDlg, CDialogEx)
END_MESSAGE_MAP()


// CTCPnetDlg 对话框



CTCPnetDlg::CTCPnetDlg(CWnd* pParent /*=NULL*/)
	: CDialogEx(IDD_TCPNET_DIALOG, pParent)
{
	m_hIcon = AfxGetApp()->LoadIcon(IDI_ICON1);
}

void CTCPnetDlg::DoDataExchange(CDataExchange* pDX)
{
	CDialogEx::DoDataExchange(pDX);
	DDX_Control(pDX, IDC_EDIT_CLIENT_LOG, m_ctrlEditClientLog);
	DDX_Control(pDX, IDC_EDIT_SERVER_LOG, m_ctrlEditServerLog);
	DDX_Control(pDX, IDC_LIST_CONNECTIONS, m_ctrlListConnections);
	//将变量绑定到动态按钮中，控件负责使用外界传输进来的变量的值
}

BEGIN_MESSAGE_MAP(CTCPnetDlg, CDialogEx)
	ON_WM_SYSCOMMAND()
	ON_WM_PAINT()
	ON_WM_QUERYDRAGICON()
	ON_WM_DESTROY()
//	ON_BN_CLICKED(IDC_START_SERVER, &CTCPnetDlg::OnStartServer)
ON_BN_CLICKED(IDC_START_SERVER, &CTCPnetDlg::OnStartServer)
ON_BN_CLICKED(IDC_CLEAR_SERVER_LOG, &CTCPnetDlg::OnClearServerLog)
ON_NOTIFY(NM_CLICK, IDC_LIST_CONNECTIONS, &CTCPnetDlg::OnClickListConnections)
ON_BN_CLICKED(IDC_SERVER_DISCONNECT, &CTCPnetDlg::OnServerDisconnet)
ON_BN_CLICKED(IDC_CLEAR_SERVER_SEND, &CTCPnetDlg::OnClearServerSend)
ON_BN_CLICKED(IDC_SERVER_SEND, &CTCPnetDlg::OnServerSend)
ON_BN_CLICKED(IDC_CONNECT, &CTCPnetDlg::OnConnect)
ON_BN_CLICKED(IDC_CLEAR_CLIENT_LOG, &CTCPnetDlg::OnClearClientLog)
ON_BN_CLICKED(IDC_CLEAR_CLIENT_SEND, &CTCPnetDlg::OnClearSend)
ON_BN_CLICKED(IDC_CLIENT_SEND, &CTCPnetDlg::OnClientSend)
ON_MESSAGE(WM_STATUS_CHANGED, OnStatusChangedMsg)
ON_MESSAGE(WM_DATA_ARRIVED, OnDataArrivedMsg)
ON_EN_CHANGE(IDC_EDIT_PORT_LOCAL, &CTCPnetDlg::OnEnChangeEditPortLocal)
ON_EN_CHANGE(IDC_EDIT_IP_LOCAL, &CTCPnetDlg::OnEnChangeEditIpLocal)
END_MESSAGE_MAP()


// CTCPnetDlg 消息处理程序

BOOL CTCPnetDlg::OnInitDialog()
{
	CDialogEx::OnInitDialog(); // 调用基类的初始化函数

	// 将“关于...”菜单项添加到系统菜单中。
	ASSERT((IDM_ABOUTBOX & 0xFFF0) == IDM_ABOUTBOX);
	ASSERT(IDM_ABOUTBOX < 0xF000);

	CMenu* pSysMenu = GetSystemMenu(FALSE); // 获取系统菜单
	if (pSysMenu != NULL)
	{
		BOOL bNameValid;
		CString strAboutMenu;
		bNameValid = strAboutMenu.LoadString(IDS_ABOUTBOX); // 加载关于对话框的字符串
		ASSERT(bNameValid);
		if (!strAboutMenu.IsEmpty())
		{
			pSysMenu->AppendMenu(MF_SEPARATOR); // 添加分隔线
			pSysMenu->AppendMenu(MF_STRING, IDM_ABOUTBOX, strAboutMenu); // 添加“关于...”菜单项
		}
	}

	// 设置此对话框的图标。当应用程序主窗口不是对话框时，框架将自动执行此操作
	SetIcon(m_hIcon, TRUE);    // 设置大图标
	SetIcon(m_hIcon, FALSE);   // 设置小图标

	// TODO: 在此添加额外的初始化代码(自行添加，初始化窗口里的一些数据)

	// 1. 初始化变量
	m_psockServer = new CTCPSocket(TCP_SOCKET_SERVER); // 创建服务端 TCP Socket 对象
	m_psockClient = new CTCPSocket(TCP_SOCKET_CLIENT); // 创建客户端 TCP Socket 对象

	// 2. 获取本机的IP和计算机名
	GetLocalHostName(m_strLocalName); // 获取本地计算机名
	GetIpAddress(m_strLocalName, m_strLocalIP); // 获取本地IP地址
	SetDlgItemText(IDC_EDIT_IP_LOCAL, m_strLocalIP); // 将本地IP地址设置到对应的编辑框
	SetDlgItemText(IDC_EDIT_IP_REMOTE, m_strLocalIP); // 将本地IP地址设置到对应的编辑框

	// 3. 设置端口
	m_nPortLocal = 1234; // 设置本地端口号为1234
	m_nPortRemote = 1234; // 设置远程端口号为1234
	CString Port;
	Port.Format("%d", m_nPortLocal); // 格式化端口号为字符串
	SetDlgItemText(IDC_EDIT_PORT_LOCAL, Port); // 将本地端口号设置到对应的编辑框
	Port.Format("%d", m_nPortRemote); // 格式化端口号为字符串
	SetDlgItemText(IDC_EDIT_PORT_REMOTE, Port); // 将远程端口号设置到对应的编辑框

	// 4. 初始化表头
	m_ctrlListConnections.InsertColumn(0, _T("IP"), LVCFMT_LEFT, 150, -1); // 插入列表控件的第一列，显示IP，左对齐，宽度150像素
	m_ctrlListConnections.InsertColumn(1, _T("number"), LVCFMT_CENTER, 80, -1); // 插入列表控件的第二列，显示number，居中对齐，宽度80像素
	m_ctrlListConnections.SetExtendedStyle(LVS_EX_FULLROWSELECT); // 设置列表控件为整行选择模式

	// 5. 状态变量初始化
	m_bServerCreated = FALSE; // 标志服务端未创建
	m_bClientConnected = FALSE; // 标志客户端未连接
	m_nCurrentSelect = -1; // 初始化当前选择为-1

	return TRUE;  // 除非将焦点设置到控件，否则返回 TRUE
}

void CTCPnetDlg::OnSysCommand(UINT nID, LPARAM lParam)
{
	if ((nID & 0xFFF0) == IDM_ABOUTBOX)
	{
		// 显示关于对话框
		CAboutDlg dlgAbout;
		dlgAbout.DoModal();
	}
	else
	{
		CDialogEx::OnSysCommand(nID, lParam);
	}
}

// 如果向对话框添加最小化按钮，则需要下面的代码
//  来绘制该图标。  对于使用文档/视图模型的 MFC 应用程序，
//  这将由框架自动完成。

void CTCPnetDlg::OnPaint()
{
	if (IsIconic())
	{
		CPaintDC dc(this); // 用于绘制的设备上下文

		SendMessage(WM_ICONERASEBKGND, reinterpret_cast<WPARAM>(dc.GetSafeHdc()), 0);

		// 使图标在工作区矩形中居中
		int cxIcon = GetSystemMetrics(SM_CXICON);
		int cyIcon = GetSystemMetrics(SM_CYICON);
		CRect rect;
		GetClientRect(&rect);
		int x = (rect.Width() - cxIcon + 1) / 2;
		int y = (rect.Height() - cyIcon + 1) / 2;

		// 绘制图标
		dc.DrawIcon(x, y, m_hIcon);
	}
	else
	{
		CDialogEx::OnPaint();
	}
}

//当用户拖动最小化窗口时系统调用此函数取得光标
//显示。
HCURSOR CTCPnetDlg::OnQueryDragIcon()
{
	return static_cast<HCURSOR>(m_hIcon);
}

BOOL CTCPnetDlg::PreTranslateMessage(MSG* pMsg)
{
	//防止按下Esc或Enter键后退出
	if (pMsg->message == WM_KEYDOWN)
	{
		//if(pMsg->wParam==VK_RETURN) return TRUE;
		if (pMsg->wParam == VK_ESCAPE) return TRUE;
	}

	return CDialog::PreTranslateMessage(pMsg);
}


void CTCPnetDlg::OnOK()
{
	CDialog::OnOK();
	DestroyWindow();
}

void CTCPnetDlg::OnCancel()
{
	CDialog::OnCancel();
	DestroyWindow();
}

void CTCPnetDlg::OnDestroy()
{
	CDialog::OnDestroy();

	delete m_psockServer;//释放服务端
	delete m_psockClient;//释放客户端
}

//获得本地计算机名称
int CTCPnetDlg::GetLocalHostName(CString& sLocalName)
{
	char szLocalName[256];
	int nRetCode;

	// 获取本地计算机名
	nRetCode = gethostname(szLocalName, sizeof(szLocalName));

	if (nRetCode != 0)
	{
		// 如果获取失败，返回错误信息
		sLocalName = _T("没有取得");
		return GetLastError();
	}

	sLocalName = szLocalName;
	return 0;
}

//获得本机IP地址
int CTCPnetDlg::GetIpAddress(const CString &sLocalName, CString &sIpAddress)
{
	struct hostent FAR * lpHostEnt = gethostbyname(sLocalName);
	if (lpHostEnt == NULL)
	{
		//获取计算机名错误
		sIpAddress = _T("");
		return GetLastError();
	}
	//获取IP地址
	LPSTR lpAddr = lpHostEnt->h_addr_list[0];
	if (lpAddr)
	{
		struct in_addr inAddr;
		memmove(&inAddr, lpAddr, 4);
		//转换为标准格式
		sIpAddress = inet_ntoa(inAddr);
		if (sIpAddress.IsEmpty())
		{
			sIpAddress = _T("没有取得");
		}
	}
	return 0;
}


/************************************************************************/
/*                          服务端                                      */
/************************************************************************/

void CTCPnetDlg::OnStartServer()// 服务端：按钮 开始服务
{
	// 获取本地端口号
	CString Port;
	GetDlgItemText(IDC_EDIT_PORT_LOCAL, Port);
	m_nPortLocal = atoi(Port.GetBuffer(0)); // atoi函数：将字符串转换成整型数

	if (m_nPortLocal < 0 || m_nPortLocal > 65535)
	{
		AfxMessageBox("请输入正确的端口!");
		return;
	}

	if (!m_bServerCreated)
	{
		// 创建服务器
		if (!m_psockServer->CreateServer(m_nPortLocal, 5))
		{
			AfxMessageBox("创建服务器出错!");
			return;
		}

		// 启动服务器
		if (!m_psockServer->StartServer(OnStatusChange, OnDataArrived, (DWORD)this))
		{
			AfxMessageBox("启动服务出错!");
			m_psockServer->Close();
			return;
		}

		m_bServerCreated = TRUE;
		SetDlgItemText(IDC_START_SERVER, _T("停止服务"));
	}
	else
	{
		// 停止服务器
		m_psockServer->Close();
		m_bServerCreated = FALSE;
		SetDlgItemText(IDC_START_SERVER, _T("开始服务"));

		// 更新列表
		m_ctrlListConnections.DeleteAllItems();
		m_nCurrentSelect = -1;
	}
}

void CTCPnetDlg::OnClearServerLog()// 服务端：按钮 清空信息
{
	// 清空服务器日志
	SetDlgItemText(IDC_EDIT_SERVER_LOG, "");
	m_ctrlEditServerLog.SetSel(0, 0);
}


void CTCPnetDlg::OnClickListConnections(NMHDR *pNMHDR, LRESULT *pResult)//服务端： list 已连接的客户端的列表
{
	LPNMITEMACTIVATE pNMItemActivate = reinterpret_cast<LPNMITEMACTIVATE>(pNMHDR);
	// TODO: 在此添加控件通知处理程序代码
	m_nCurrentSelect = m_ctrlListConnections.GetSelectionMark();
	*pResult = 0;
}


void CTCPnetDlg::OnServerDisconnet()//服务端：按钮 断开连接(可手动选择需要断开的客户端)
{
	if (m_nCurrentSelect == -1)
	{
		AfxMessageBox("请先在列表中选择需要断开的连接!");
		return;
	}

	int n;
	n = atoi(m_ctrlListConnections.GetItemText(m_nCurrentSelect, 1));

	//断开
	m_psockServer->Disconnect(n);//断开选择的客户端

	CString Status;
	Status = m_ctrlListConnections.GetItemText(m_nCurrentSelect, 0) + "手工断开!" + "\r\n";

	//更新列表
	m_ctrlListConnections.DeleteItem(m_nCurrentSelect);
	m_nCurrentSelect = -1;

	//更新显示 服务器消息框中显示连接
	AddMessage(Status, 0);
}

void CTCPnetDlg::OnServerSend()//服务端： 按钮 发送数据
{
	if (m_nCurrentSelect == -1)
	{
		AfxMessageBox("请先在列表中选择需要发送数据的连接!");
		return;
	}

	int n;
	CString Ip, msg;
	Ip = m_ctrlListConnections.GetItemText(m_nCurrentSelect, 0);
	n = atoi(m_ctrlListConnections.GetItemText(m_nCurrentSelect, 1));

	//发送数据

	CString senddata;
	GetDlgItemText(IDC_EDIT_SERVER_SEND, senddata);
	int nRet = m_psockServer->SendServer(n, senddata.GetBuffer(0), senddata.GetLength());

	//更新显示
	if (nRet>0)
	{
		msg = "向客户端：" + Ip + "  发送:" + senddata.Left(nRet) + "\r\n";
		AddMessage(msg, 0);
	}

}

void CTCPnetDlg::OnClearServerSend()//服务端： 按钮 清空数据
{
	SetDlgItemText(IDC_EDIT_SERVER_SEND, "");
}

/************************************************************************/
/*                          客户端                                      */
/************************************************************************/

void CTCPnetDlg::OnConnect()//客户端: 按钮 连接
{
	if (!m_bClientConnected)
	{
		// 获取远程端口号
		CString Port;
		GetDlgItemText(IDC_EDIT_PORT_REMOTE, Port);
		m_nPortRemote = atoi(Port.GetBuffer(0));
		GetDlgItemText(IDC_EDIT_IP_REMOTE, m_strRemoteIP);

		// 检查端口号范围
		if (m_nPortRemote < 0 || m_nPortRemote>65535)
		{
			AfxMessageBox("请输入正确的端口!");
			return;
		}

		// 连接远程主机
		if (!m_psockClient->Connect(m_strRemoteIP, m_nPortRemote))
		{
			AfxMessageBox("连接出错!");
			return;
		}
		// 启动数据接收
		if (!m_psockClient->StartReceiving(OnStatusChange, OnDataArrived, (DWORD)this))
		{
			AfxMessageBox("启动数据接收出错!");
			m_psockClient->Close();
			return;
		}
		m_bClientConnected = TRUE;
		SetDlgItemText(IDC_CONNECT, _T("断开连接"));

		// 更新显示状态
		CString Status;
		Status = "已与服务端" + m_strRemoteIP + "连接" + "\r\n";
		AddMessage(Status, 1);
	}
	else
	{
		// 断开连接
		m_psockClient->Close();
		m_bClientConnected = FALSE;
		SetDlgItemText(IDC_CONNECT, _T("连接"));
	}
}


void CTCPnetDlg::OnClearClientLog()//客户端：按钮 清空信息
{
	SetDlgItemText(IDC_EDIT_CLIENT_LOG, "");
	m_ctrlEditClientLog.SetSel(0, 0);
}


void CTCPnetDlg::OnClearSend()//客户端：按钮 清空数据
{
	SetDlgItemText(IDC_CLEAR_CLIENT_SEND, "");
}


void CTCPnetDlg::OnClientSend()//客户端：按钮 发送数据
{
	CString senddata;
	GetDlgItemText(IDC_EDIT_CLIENT_SEND, senddata);
	int nRet = m_psockClient->SendClient(senddata.GetBuffer(0), senddata.GetLength());//判断需要发送的数据是否为空

	CString msg;
	//更新客户端显示
	if (nRet>0)
	{
		msg = "向服务端：" + m_strRemoteIP + " 发送:" + senddata.Left(nRet) + "\r\n";
		AddMessage(msg, 1);
	}
}

void CTCPnetDlg::OnStatusChange(char *data, int length, DWORD userdata)//状态回调
{
	CTCPnetDlg *pWnd = (CTCPnetDlg *)userdata;
	::SendMessage(pWnd->m_hWnd, WM_STATUS_CHANGED, (WPARAM)data, LPARAM(length));
}

LONG CTCPnetDlg::OnStatusChangedMsg(WPARAM wParam, LPARAM lParam)
{
	//处理收到的数据
	int length = (int)lParam;
	char *data = (char*)wParam;

	CString Status;

	int no;
	int op;
	char n[3];

	//分析数据
	//服务器数据
	if (data[0] == 'S')
	{
		Status = CString(data + 1).Left(15);
		if (data[16] == 'C')
		{
			Status += "连接\r\n";
			op = 0;
		}
		if (data[16] == 'D')
		{
			Status += "断开\r\n";
			op = 1;
		}
		memcpy(n, data + 17, 3);
		no = atoi(n);
		AddMessage(Status, 0);
		Status = CString(data + 1).Left(15);
		UpdateList(Status, no, op);
	}

	//客户端数据
	if (data[0] == 'C')
	{
		if (data[1] == 'D')
		{
			Status = m_strRemoteIP + "断开" + "\r\n";
			AddMessage(Status, 1);
		}
	}

	return 0;
}

void CTCPnetDlg::OnDataArrived(char* data, int length, DWORD userdata)//数据回调
{
	// 处理数据到达
	CTCPnetDlg* pWnd = (CTCPnetDlg*)userdata;
	::SendMessage(pWnd->m_hWnd, WM_DATA_ARRIVED, (WPARAM)data, LPARAM(length));
}

LONG CTCPnetDlg::OnDataArrivedMsg(WPARAM wParam, LPARAM lParam)
{
	// 处理收到的数据
	int length = (int)lParam;
	char* data = (char*)wParam;

	CString Data;

	// 分析数据
	if (data[0] == 'S') // 服务器接收到的数据
	{
		Data = "客户端" + CString(data + 1).Left(15);
		Data += "发送:";
		Data += CString(data + 21).Left(length - 21);
		Data += "\r\n";
		AddMessage(Data, 0);
	}

	if (data[0] == 'C') // 客户端接收到的数据
	{
		Data = "服务端 " + m_strRemoteIP + "发送:" + CString(data + 1).Left(length - 1) + "\r\n";
		AddMessage(Data, 1);
	}

	return 0;
}

void CTCPnetDlg::AddMessage(LPCTSTR msg, int which)//which用于判断收到的数据显示在服务端还是客户端
{
	CString Message;

	if (which == 0)
	{
		//服务器
		GetDlgItemText(IDC_EDIT_SERVER_LOG, Message);
		Message += msg;
		SetDlgItemText(IDC_EDIT_SERVER_LOG, Message);
		m_ctrlEditServerLog.SetSel(Message.GetLength(), Message.GetLength());
	}
	else
	{
		//客户端
		GetDlgItemText(IDC_EDIT_CLIENT_LOG, Message);
		Message += msg;
		SetDlgItemText(IDC_EDIT_CLIENT_LOG, Message);
		m_ctrlEditClientLog.SetSel(Message.GetLength(), Message.GetLength());
	}
}

void CTCPnetDlg::UpdateList(LPCTSTR Ip, int No, int Operation)
{
	if (Operation == 0)
	{
		//连接
		CString no;
		no.Format("%d", No);
		m_ctrlListConnections.InsertItem(m_ctrlListConnections.GetItemCount(), Ip, 0);
		m_ctrlListConnections.SetItemText(m_ctrlListConnections.GetItemCount() - 1, 1, no);
	}
	else
	{
		//断开
		int i;
		int n;
		for (i = 0; i<m_ctrlListConnections.GetItemCount(); i++)
		{
			n = atoi(m_ctrlListConnections.GetItemText(i, 1));
			if (n == No)
			{
				break;
			}
		}
		m_ctrlListConnections.DeleteItem(i);
	}

	m_nCurrentSelect = -1;//重置为负一
}



void CTCPnetDlg::OnEnChangeEditPortLocal()
{
	// TODO:  如果该控件是 RICHEDIT 控件，它将不
	// 发送此通知，除非重写 CDialogEx::OnInitDialog()
	// 函数并调用 CRichEditCtrl().SetEventMask()，
	// 同时将 ENM_CHANGE 标志“或”运算到掩码中。

	// TODO:  在此添加控件通知处理程序代码
}


void CTCPnetDlg::OnEnChangeEditIpLocal()
{
	// TODO:  如果该控件是 RICHEDIT 控件，它将不
	// 发送此通知，除非重写 CDialogEx::OnInitDialog()
	// 函数并调用 CRichEditCtrl().SetEventMask()，
	// 同时将 ENM_CHANGE 标志“或”运算到掩码中。

	// TODO:  在此添加控件通知处理程序代码
}
