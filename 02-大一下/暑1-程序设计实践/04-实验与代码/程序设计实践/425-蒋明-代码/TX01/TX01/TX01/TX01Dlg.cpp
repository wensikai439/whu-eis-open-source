
// TX01Dlg.cpp : 实现文件
//

#include "stdafx.h"
#include "TX01.h"
#include "TX01Dlg.h"
#include "afxdialogex.h"

#ifdef _DEBUG
#define new DEBUG_NEW
#endif


// CTX01Dlg 对话框



CTX01Dlg::CTX01Dlg(CWnd* pParent /*=NULL*/)
	: CDialogEx(CTX01Dlg::IDD, pParent)
	, m_EDIT_RECV(_T(""))
{
	m_hIcon = AfxGetApp()->LoadIcon(IDR_MAINFRAME);
}

void CTX01Dlg::DoDataExchange(CDataExchange* pDX)
{
	CDialogEx::DoDataExchange(pDX);
	DDX_Control(pDX, IDC_DATA_DELETE, m_delete);
	
	DDX_Text(pDX, IDC_EDIT_RECV, m_EDIT_RECV);
}

BEGIN_MESSAGE_MAP(CTX01Dlg, CDialogEx)
	ON_WM_PAINT()
	ON_WM_QUERYDRAGICON()
	ON_BN_CLICKED(IDC_BTN_COMMCONTRAL, &CTX01Dlg::OnBnClickedBtnCommcontral)
	ON_BN_CLICKED(IDC_BTN_SEND, &CTX01Dlg::OnBnClickedBtnSend)
	ON_BN_CLICKED(IDC_DATA_DELETE, &CTX01Dlg::OnBnClickedDataDelete)
	ON_EN_CHANGE(IDC_EDIT_SEND, &CTX01Dlg::OnEnChangeEditSend)
END_MESSAGE_MAP()


// CTX01Dlg 消息处理程序

BOOL CTX01Dlg::OnInitDialog()
{
	CDialogEx::OnInitDialog();

	// 设置此对话框的图标。  当应用程序主窗口不是对话框时，框架将自动
	//  执行此操作
	SetIcon(m_hIcon, TRUE);			// 设置大图标
	SetIcon(m_hIcon, FALSE);		// 设置小图标


	InitComboBox();

	// TODO:  在此添加额外的初始化代码

	return TRUE;  // 除非将焦点设置到控件，否则返回 TRUE
}

void CTX01Dlg::InitComboBox()
{
	//串口设置
	CComboBox * pComboComm = (CComboBox *)GetDlgItem(IDC_COMBO_COMM);
	ASSERT(pComboComm);
	for (int i = 1; i <= 8;i++)
	{
		CString strComm;
		strComm.Format(_T("COM%d"), i);
		pComboComm->AddString(strComm);
	}
	pComboComm->SetCurSel(0);//选择默认值

	//波特率设置
	CComboBox * pComboBaudRate = (CComboBox *)GetDlgItem(IDC_COMBO_BAUDRATE);
	ASSERT(pComboBaudRate);
	pComboBaudRate->SetItemData(pComboBaudRate->AddString(_T("300")), 300);
	pComboBaudRate->SetItemData(pComboBaudRate->AddString(_T("600")), 600);
	pComboBaudRate->SetItemData(pComboBaudRate->AddString(_T("1200")), 1200);
	pComboBaudRate->SetItemData(pComboBaudRate->AddString(_T("2400")), 2400);
	pComboBaudRate->SetItemData(pComboBaudRate->AddString(_T("4800")), 4800);
	pComboBaudRate->SetItemData(pComboBaudRate->AddString(_T("9600")), 9600);
	pComboBaudRate->SetItemData(pComboBaudRate->AddString(_T("19200")), 19200);
	pComboBaudRate->SetItemData(pComboBaudRate->AddString(_T("38400")), 38400);
	pComboBaudRate->SetItemData(pComboBaudRate->AddString(_T("43000")), 43000);
	pComboBaudRate->SetItemData(pComboBaudRate->AddString(_T("56000")), 56000);
	pComboBaudRate->SetItemData(pComboBaudRate->AddString(_T("57600")), 57600);
	pComboBaudRate->SetItemData(pComboBaudRate->AddString(_T("115200")), 115200);
	pComboBaudRate->SetCurSel(5);//默认选择9600


	//奇偶校验位设置
	CComboBox * pComboCheckBit = (CComboBox *)GetDlgItem(IDC_COMBO_CHECKBIT);
	ASSERT(pComboCheckBit);
	pComboCheckBit->SetItemData(pComboCheckBit->AddString(_T("无NULL")), NOPARITY);
	pComboCheckBit->SetItemData(pComboCheckBit->AddString(_T("奇ODD")), ODDPARITY);
	pComboCheckBit->SetItemData(pComboCheckBit->AddString(_T("偶EVEN")), EVENPARITY);
	pComboCheckBit->SetCurSel(0);//选择默认值

	//数据位设置
	CComboBox * pComboDataBit = (CComboBox *)GetDlgItem(IDC_COMBO_DATABIT);
	ASSERT(pComboDataBit);
	pComboDataBit->SetItemData(pComboDataBit->AddString(_T("6")), 6);
	pComboDataBit->SetItemData(pComboDataBit->AddString(_T("7")), 7);
	pComboDataBit->SetItemData(pComboDataBit->AddString(_T("8")), 8);
	pComboDataBit->SetCurSel(2);//选择默认值

	//停止位设置
	CComboBox * pComboStopBit = (CComboBox *)GetDlgItem(IDC_COMBO_STOPBIT);
	ASSERT(pComboStopBit);
	pComboStopBit->SetItemData(pComboStopBit->AddString(_T("1")), ONESTOPBIT);
	pComboStopBit->SetItemData(pComboStopBit->AddString(_T("2")), TWOSTOPBITS);
	pComboStopBit->SetCurSel(0);//选择默认值
}

// 如果向对话框添加最小化按钮，则需要下面的代码
//  来绘制该图标。  对于使用文档/视图模型的 MFC 应用程序，
//  这将由框架自动完成。

void CTX01Dlg::OnPaint()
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
HCURSOR CTX01Dlg::OnQueryDragIcon()
{
	return static_cast<HCURSOR>(m_hIcon);
}



void CTX01Dlg::OnBnClickedBtnCommcontral()
{
	// TODO:  在此添加控件通知处理程序代码
	static BOOL bIsOpen = FALSE;
	CButton* pBtnCommControl = (CButton*)GetDlgItem(IDC_BTN_COMMCONTRAL);
	ASSERT(pBtnCommControl);

	CComboBox* pComboBoxComm = (CComboBox*)GetDlgItem(IDC_COMBO_COMM);
	ASSERT(pComboBoxComm);
	int nSel = pComboBoxComm->GetCurSel();
	CString strComm;
	pComboBoxComm->GetLBText(nSel,strComm);

	CComboBox* pComboBoxBaudrate = (CComboBox*)GetDlgItem(IDC_COMBO_BAUDRATE);
	ASSERT(pComboBoxBaudrate);
	nSel = pComboBoxBaudrate->GetCurSel();
	DWORD dwBaudrate = (DWORD)pComboBoxBaudrate->GetItemData(nSel);

	CComboBox* pComboBoxCheckbit = (CComboBox*)GetDlgItem(IDC_COMBO_CHECKBIT);
	ASSERT(pComboBoxCheckbit);
	nSel = pComboBoxCheckbit->GetCurSel();
	BYTE byParity = (BYTE)pComboBoxCheckbit->GetItemData(nSel);

	CComboBox* pComboBoxDatabit = (CComboBox*)GetDlgItem(IDC_COMBO_DATABIT);
	ASSERT(pComboBoxDatabit);
	nSel = pComboBoxDatabit->GetCurSel();
	BYTE byDataSize = (BYTE)pComboBoxDatabit->GetItemData(nSel);

	CComboBox* pComboBoxStopbit = (CComboBox*)GetDlgItem(IDC_COMBO_STOPBIT);
	ASSERT(pComboBoxStopbit);
	nSel = pComboBoxStopbit->GetCurSel();
	BYTE byStopBits = (BYTE)pComboBoxStopbit->GetItemData(nSel);

	if (!bIsOpen)
	{
		bIsOpen = gSerialPort.OpenComm(strComm);
		if (bIsOpen)
		{
			BOOL bRet = gSerialPort.SetCommState(dwBaudrate, byParity, byDataSize, byStopBits);
			if (!bRet)
			{
				gSerialPort.CloseComm();
				AfxMessageBox(_T("设置串口属性失败！"));
				return;
			}

			bRet = gSerialPort.SetupComm(1024, 1024);
			if (!bRet)
			{
				gSerialPort.CloseComm();
				AfxMessageBox(_T("设置串口输入输出缓冲区失败！"));
				return;
			}

			bRet = gSerialPort.PurgeComm(PURGE_RXABORT | PURGE_RXABORT | PURGE_TXCLEAR | PURGE_RXCLEAR);
			if (!bRet)
			{
				gSerialPort.CloseComm();
				AfxMessageBox(_T("无法清除串口的错误状态！"));
				return;
			}

			bRet = gSerialPort.SetCommMask(EV_RXCHAR);
			if (!bRet)
			{
				gSerialPort.CloseComm();
				AfxMessageBox(_T("设置串口时间出错！"));
				return;
			}

			gSerialPort.StartComm();
			
			bIsOpen = TRUE;
			pBtnCommControl->SetWindowText(_T("关闭串口"));
		}
		else
		{
			pBtnCommControl->SetWindowText(_T("打开串口"));
		}
	}
	else
	{
		gSerialPort.CloseComm();
		bIsOpen = FALSE;
		pBtnCommControl->SetWindowText(_T("打开串口"));
	}
}


void CTX01Dlg::OnBnClickedBtnSend()
{
	if (NULL == gSerialPort.m_hComm)
	{
		AfxMessageBox(_T("请打开串口后发送数据！"));
		return;
	}
	CEdit* pEditSend = (CEdit*)GetDlgItem(IDC_EDIT_SEND);
	ASSERT(pEditSend);
	CEdit* pEditRecv = (CEdit*)GetDlgItem(IDC_EDIT_RECV);
	ASSERT(pEditRecv);

	CString strSend;
	CString strRecv;
	pEditSend->GetWindowText(strSend);
	strSend = strSend.Trim(); // 去掉空格等修饰
	if (strSend.IsEmpty())
	{
		return;
	}

	OVERLAPPED overlappedWrite;
	ZeroMemory(&overlappedWrite, sizeof(OVERLAPPED));
	overlappedWrite.hEvent = CreateEvent(NULL, TRUE, FALSE, NULL);

	int nLen = (strSend.GetLength() + 1) * sizeof(TCHAR);
	DWORD dwWrite = 0;//通过发送数据
	gSerialPort.WriteFile((TCHAR*)strSend.GetBuffer(), nLen, &dwWrite, &overlappedWrite);

	pEditSend->SetWindowText(_T(""));

	pEditRecv->GetWindowText(strRecv);
	if (pReceiveChange)
	{
		strRecv += _T("MY:")+strSend + _T("\r\n"); // 换行
	}
	else
	{
		strRecv += strSend; // 不换行
	}
	pEditRecv->SetWindowText(strRecv);

	CloseHandle(overlappedWrite.hEvent);
	Sleep(100);
}


void CTX01Dlg::OnBnClickedDataDelete()
{
	CEdit* pEditRecv = (CEdit*)GetDlgItem(IDC_EDIT_RECV);
	ASSERT(pEditRecv);
	pEditRecv->SetWindowText(_T("")); // 清空编辑框数据
}



void CTX01Dlg::OnEnChangeEditSend()
{
	// TODO:  如果该控件是 RICHEDIT 控件，它将不
	// 发送此通知，除非重写 CDialogEx::OnInitDialog()
	// 函数并调用 CRichEditCtrl().SetEventMask()，
	// 同时将 ENM_CHANGE 标志“或”运算到掩码中。

	// TODO:  在此添加控件通知处理程序代码
}
