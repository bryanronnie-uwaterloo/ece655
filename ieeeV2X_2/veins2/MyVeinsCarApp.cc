//
// Copyright (C) 2016 David Eckhoff <david.eckhoff@fau.de>
//
// Documentation for these modules is at http://veins.car2x.org/
//
// SPDX-License-Identifier: GPL-2.0-or-later
//
// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2 of the License, or
// (at your option) any later version.
//
// This program is distributed in the hope that it will be useful,
// but WITHOUT ANY WARRANTY; without even the implied warranty of
// MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
// GNU General Public License for more details.
//
// You should have received a copy of the GNU General Public License
// along with this program; if not, write to the Free Software
// Foundation, Inc., 59 Temple Place, Suite 330, Boston, MA  02111-1307  USA
//

#include "MyVeinsCarApp.h"
#include "MyVeinsRSUApp.h"

using namespace veins;

Define_Module(veins::MyVeinsCarApp);

const simsignal_t MyVeinsCarApp::generatedPktSignal = registerSignal("MyVeinsCarApp_app_sigPktGenTime");
const simsignal_t MyVeinsCarApp::generatedPkt_app2_Signal = registerSignal("MyVeinsCarApp_app2_sigPktGenTime");

void MyVeinsCarApp::initialize(int stage)
{
    MyBaseApp::initialize(stage);
    if (stage == 0) {
        // Initializing members and pointers of your application goes here
        sendWSMEvt = new cMessage("WSM evt", SEND_WSM_EVT);
        sendWSMEvt_app2 = new cMessage("WSM2 evt", SEND_WSM_EVT + 1);
        
        subscribedServiceSenderMAC = LAddress::L2BROADCAST();
        subscribedServiceSenderMAC_app2 = LAddress::L2BROADCAST();
        
        currentSubscribedServiceId = -1;
        currentSubscribedServiceId_app2 = -1;
    }
    else if (stage == 1) {
        // Get User Priorities from parameters
        userPriority1 = par("UP1").intValue();
        userPriority2 = par("UP2").intValue();
        
        if (!dataOnSch)
        {
            wsmInterval = simtime_t(par("wsmInterval").doubleValue(), SIMTIME_US);
            wsmInterval_app2 = simtime_t(par("wsmInterval_app2").doubleValue(), SIMTIME_US);
            
            scheduleAt(simTime() + wsmInterval, sendWSMEvt);
            scheduleAt(simTime() + wsmInterval_app2, sendWSMEvt_app2);
        }
    }
}

void MyVeinsCarApp::finish()
{
    MyBaseApp::finish();
    // statistics recording goes here
    //recordScalar("totalGenneratedPacketsByAllCars", gen_pkts_count);
}

void MyVeinsCarApp::onBSM(DemoSafetyMessage* bsm)
{
    MyBaseApp::onBSM(bsm);
    // Your application has received a beacon message from another car or RSU
    // code for handling the message goes here
    /*if (hasStopped == false)
    {
        traciVehicle->setSpeedMode(0x1f);
        traciVehicle->setSpeed(0);
        hasStopped = true;
    }
    else
    {
        traciVehicle->setSpeedMode(0x1f);
        traciVehicle->setSpeed(20);
        hasStopped =false;
    }*/
}

void MyVeinsCarApp::onWSM(BaseFrame1609_4* wsm)
{

   // if(wsm->getRecipientAddress()!=LAddress::L2BROADCAST())
    //{
   //     subscribedServiceSenderMAC = wsm->getSenderAddress();
    //}
    MyBaseApp::onWSM(wsm);
    // Your application has received a data message from another car or RSU
    // code for handling the message goes here, see TraciDemo11p.cc for examples
}

void MyVeinsCarApp::onWSA(DemoServiceAdvertisment* wsa)
{
    // Handle service advertisements for dual applications
    // Service ID 1 -> App1, Service ID 2 -> App2
    
    if (wsa->getPsid() == 1) {
        // Handle App1 service advertisement
        int temp_currentSubscribedServiceId = currentSubscribedServiceId;
        if (currentSubscribedServiceId == -1)
        {
            mac->changeServiceChannel(static_cast<Channel>(wsa->getTargetChannel()));
            currentSubscribedServiceId = wsa->getPsid();
        }
        else if (currentSubscribedServiceId != wsa->getPsid())
        {
            stopService();
            mac->changeServiceChannel(static_cast<Channel>(wsa->getTargetChannel()));
            currentSubscribedServiceId = wsa->getPsid();
        }
        
        if (temp_currentSubscribedServiceId != currentSubscribedServiceId)
        {
            cancelEvent(sendWSMEvt);
            subscribedServiceSenderMAC = (check_and_cast<BaseFrame1609_4*>(wsa))->getSenderAddress();
            wsmInterval = simtime_t(par("wsmInterval").doubleValue(), SIMTIME_US);
            scheduleAt(simTime() + wsmInterval, sendWSMEvt);
        }
    }
    else if (wsa->getPsid() == 2) {
        // Handle App2 service advertisement
        int temp_currentSubscribedServiceId_app2 = currentSubscribedServiceId_app2;
        if (currentSubscribedServiceId_app2 == -1)
        {
            mac->changeServiceChannel(static_cast<Channel>(wsa->getTargetChannel()));
            currentSubscribedServiceId_app2 = wsa->getPsid();
        }
        else if (currentSubscribedServiceId_app2 != wsa->getPsid())
        {
            stopService();
            mac->changeServiceChannel(static_cast<Channel>(wsa->getTargetChannel()));
            currentSubscribedServiceId_app2 = wsa->getPsid();
        }
        
        if (temp_currentSubscribedServiceId_app2 != currentSubscribedServiceId_app2)
        {
            cancelEvent(sendWSMEvt_app2);
            subscribedServiceSenderMAC_app2 = (check_and_cast<BaseFrame1609_4*>(wsa))->getSenderAddress();
            wsmInterval_app2 = simtime_t(par("wsmInterval_app2").doubleValue(), SIMTIME_US);
            scheduleAt(simTime() + wsmInterval_app2, sendWSMEvt_app2);
        }
    }
}


void MyVeinsCarApp::handlePositionUpdate(cObject* obj)
{
    MyBaseApp::handlePositionUpdate(obj);
    // the vehicle has moved. Code that reacts to new positions goes here.
    // member variables such as currentPosition and currentSpeed are updated in the parent class
}

void MyVeinsCarApp::handleSelfMsg(cMessage* msg)
{
    if (msg->getKind() == SEND_WSM_EVT)
        prepareAppMessage();
    else if (msg->getKind() == SEND_WSM_EVT + 1)
        prepareApp2Message();
    else
        MyBaseApp::handleSelfMsg(msg);
}

void MyVeinsCarApp::prepareAppMessage()
{
    BaseFrame1609_4* wsm = new BaseFrame1609_4();
    populateWSM(wsm, dataOnSch? LAddress::L2BROADCAST():subscribedServiceSenderMAC);
    wsm->setUserPriority(userPriority1);  // Set App1 user priority
    
    emit(generatedPktSignal, (wsm->getCreationTime()).dbl() );
    totalGeneratedWSMs_inAllCars++;
    sendDown(wsm);

    simtime_t nextWSM = simTime();
    wsmInterval = simtime_t(par("wsmInterval").doubleValue(), SIMTIME_US);
    nextWSM = simTime() + wsmInterval;
    scheduleAt(nextWSM, sendWSMEvt);
}

void MyVeinsCarApp::prepareApp2Message()
{
    BaseFrame1609_4* wsm = new BaseFrame1609_4();
    populateWSM(wsm, dataOnSch? LAddress::L2BROADCAST():subscribedServiceSenderMAC_app2);
    wsm->setUserPriority(userPriority2);  // Set App2 user priority
    
    emit(generatedPkt_app2_Signal, (wsm->getCreationTime()).dbl() );
    totalGeneratedWSMs_inAllCars++;
    sendDown(wsm);

    simtime_t nextWSM = simTime();
    wsmInterval_app2 = simtime_t(par("wsmInterval_app2").doubleValue(), SIMTIME_US);
    nextWSM = simTime() + wsmInterval_app2;
    scheduleAt(nextWSM, sendWSMEvt_app2);
}

MyVeinsCarApp::~MyVeinsCarApp()
{
    cancelAndDelete(sendWSMEvt);
    cancelAndDelete(sendWSMEvt_app2);
}
