#pragma once
#include <afxsock.h>
#include <vector>
#include<string>
class CMFClient :
    public CSocket
{
public:
    
    virtual void OnReceive(int nErrorCode);
    std::string GetAllReceivedMessages();
};

