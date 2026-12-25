#include "stdafx.h"
#include "ThreadComm.h"
#include "TX01Dlg.h"
#include "SerialPort.h"
#include "resource.h"
#include "TX01.h"

CThreadComm::CThreadComm()
{
}


CThreadComm::~CThreadComm()
{
}

void CThreadComm::run()//从串口读取数据、处理接收到的数据、更新用户界面以及处理重叠读取操作
{
    // 暂停执行100毫秒
    Sleep(100);

    // 获取应用程序的主窗口
    CWnd* pWinApp = (CWnd*)AfxGetApp()->m_pMainWnd;
    if (NULL == pWinApp)
    {
        return;
    }

    // 获取与线程关联的串口
    CSerialPort* pSerialPort = (CSerialPort*)GetThreadData();
    if (NULL == pSerialPort)
    {
        return;
    }

    // 初始化用于通信的变量
    DWORD dwError = 0;
    COMSTAT comStat;
    BOOL bRet = TRUE;
    TCHAR recvTemp[512]; // 临时缓冲区
    ZeroMemory(recvTemp, sizeof(recvTemp));

    TCHAR recvBuf[4096]; // 实际缓冲区
    ZeroMemory(recvBuf, sizeof(recvBuf));

    DWORD dwRead = 0;
    int nLength = 0;

    // 清除通信错误并检查输入缓冲区是否有数据
    pSerialPort->ClearCommError(&dwError, &comStat);
    if (comStat.cbInQue > 0)
    {
        // 读取串口数据
        OVERLAPPED overlappedRead;
        ZeroMemory(&overlappedRead, sizeof(OVERLAPPED));
        overlappedRead.hEvent = CreateEvent(NULL, TRUE, FALSE, NULL);

        if (comStat.cbInQue < 512)
        {
            bRet = pSerialPort->ReadFile(recvTemp, comStat.cbInQue, &dwRead, &overlappedRead);
        }
        else
        {
            bRet = pSerialPort->ReadFile(recvTemp, 500, &dwRead, &overlappedRead);
        }

        // 处理接收到的数据
        if (comStat.cbInQue >= dwRead)
        {
            nLength = 0;
            memcpy(recvBuf + nLength, recvTemp, dwRead);
            nLength += dwRead;
        }

        // 关闭事件句柄
        CloseHandle(overlappedRead.hEvent);

        // 如果所有数据都已读取，则更新用户界面
        if (comStat.cbInQue == dwRead)
        {
            nLength = 0;
            CEdit* pEditRecv = (CEdit*)pWinApp->GetDlgItem(IDC_EDIT_RECV);
            if (pEditRecv)
            {
                CString strRecv;
                pEditRecv->GetWindowText(strRecv);
                strRecv += _T("YOUR: ");
                strRecv += recvBuf;
                // 添加换行符
                strRecv += _T("\r\n");
                pEditRecv->SetWindowText(strRecv);
            }
        }

        // 处理重叠读取操作
        if (!bRet)
        {
            if (ERROR_IO_PENDING == GetLastError())
            {
                while (!bRet)
                {
                    bRet = pSerialPort->GetOverlappedResult(NULL, &dwRead, TRUE);
                    if (GetLastError() != ERROR_IO_INCOMPLETE)
                    {
                        pSerialPort->ClearCommError(&dwError, &comStat);
                        break;
                    }
                }
            }
        }
    }
}