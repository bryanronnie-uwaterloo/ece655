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

#include "MyVeinsRSUApp.h"
#include "MyMac1609_4.h"
#include "MyVeinsCarApp.h"
#include <cmath>

using namespace veins;

Define_Module(veins::MyVeinsRSUApp);

void MyVeinsRSUApp::initialize(int stage)
{
    MyBaseApp::initialize(stage);
    if (stage == 0) {
        // Initializing members and pointers of your application goes here
        pktDelaySignal = registerSignal("MyVeinsRSUApp_app_sigPktDelay");
        receivedPktGenTimeSignal = registerSignal("MyVeinsRSUApp_app_sigReceivedPktGenTime");
        receivedPktSendTimeSignal = registerSignal("MyVeinsRSUApp_app_sigReceivedPktSendTime");
        totalReveivedWSMs = 0;
        totalPacketsDelay = 0.0;
        total_sent_pkts_byAllCars = 0;
        
        // Initialize separate statistics for App1 and App2
        totalGeneratedWSMs_app1 = 0;
        totalGeneratedWSMs_app2 = 0;
        totalReceivedWSMs_app1 = 0;
        totalReceivedWSMs_app2 = 0;
        totalPacketsDelay_app1 = 0.0;
        totalPacketsDelay_app2 = 0.0;
        
        // Get UP1 and UP2 from RSU module parameters (or use default values from lab)
        // These are global configuration values for all cars
        UP1 = par("UP1").intValue();
        UP2 = par("UP2").intValue();
        
        // Create second WSA event for dual service broadcasting
        sendWSA2Evt = new cMessage("wsa2", SEND_WSA_EVT + 1);
    }
    else if (stage == 1) {
        getSimulation()->getSystemModule()->subscribe(MyMac1609_4::sigCarPktSent, this);
        // Subscribe to App1 and App2 generation signals
        getSimulation()->getSystemModule()->subscribe(MyVeinsCarApp::generatedPktSignal, this);
        getSimulation()->getSystemModule()->subscribe(MyVeinsCarApp::generatedPkt_app2_Signal, this);

        // Lab 2: Start two services with different service IDs
        if(sendWSA && dataOnSch) {
            startService(Channel::sch1, 1 , "Service 1");  // Service ID 1 for App1
            
            // Schedule second WSA for Service ID 2 (App2)
            simtime_t wsa2Time = simTime() + uniform(0, wsaInterval);
            scheduleAt(wsa2Time, sendWSA2Evt);
        }
    }
}

MyVeinsRSUApp::~MyVeinsRSUApp()
{
    findHost()->unsubscribe(MyMac1609_4::sigCarPktSent, this);
    cancelAndDelete(sendWSA2Evt);
}

void MyVeinsRSUApp::handleSelfMsg(cMessage* msg)
{
    if (msg->getKind() == SEND_WSA_EVT + 1) {
        sendWSA2();
    }
    else {
        MyBaseApp::handleSelfMsg(msg);
    }
}

void MyVeinsRSUApp::sendWSA2()
{
    // Send WSA for Service 2 (App2)
    DemoServiceAdvertisment* wsa = new DemoServiceAdvertisment();
    populateWSM(wsa);
    wsa->setPsid(2);  // Service ID 2 for App2
    wsa->setChannelNumber(static_cast<int>(Channel::sch1));
    wsa->setTargetChannel(static_cast<int>(Channel::sch1));
    wsa->setServiceDescription("Service 2");
    sendDown(wsa);
    
    // Schedule next WSA2
    simtime_t nextWSA2 = simTime() + wsaInterval;
    scheduleAt(nextWSA2, sendWSA2Evt);
}

void MyVeinsRSUApp::finish()
{
    MyBaseApp::finish();
    // Overall statistics
    recordScalar("totalGeneratedWSMs_fromAllCars", totalGeneratedWSMs_inAllCars);
    recordScalar("totalReceivedWSMs_fromAllCars", totalReveivedWSMs);
    recordScalar("average_delay", totalReveivedWSMs == 0? (totalGeneratedWSMs_inAllCars > 0 ? SimTime::getMaxTime() :0 ): (totalPacketsDelay*1.0) / totalReveivedWSMs);
    recordScalar("aPDR", totalGeneratedWSMs_inAllCars == 0? 0 : (totalReveivedWSMs*1.0) / totalGeneratedWSMs_inAllCars);
    recordScalar("totalSentPackets_byAllCars", total_sent_pkts_byAllCars);
    recordScalar("mPDR", total_sent_pkts_byAllCars ==0? 0 : (totalReveivedWSMs*1.0) / total_sent_pkts_byAllCars);
    
    // Separate statistics for App1 and App2 (Lab 2 Part 1.3)
    recordScalar("totalGeneratedWSMs_app1", totalGeneratedWSMs_app1);
    recordScalar("totalGeneratedWSMs_app2", totalGeneratedWSMs_app2);
    recordScalar("totalReceivedWSMs_app1", totalReceivedWSMs_app1);
    recordScalar("totalReceivedWSMs_app2", totalReceivedWSMs_app2);
    recordScalar("average_delay_app1", totalReceivedWSMs_app1 == 0? (totalGeneratedWSMs_app1 > 0 ? SimTime::getMaxTime() : 0) : (totalPacketsDelay_app1*1.0) / totalReceivedWSMs_app1);
    recordScalar("average_delay_app2", totalReceivedWSMs_app2 == 0? (totalGeneratedWSMs_app2 > 0 ? SimTime::getMaxTime() : 0) : (totalPacketsDelay_app2*1.0) / totalReceivedWSMs_app2);
    recordScalar("aPDR_app1", totalGeneratedWSMs_app1 == 0? 0 : (totalReceivedWSMs_app1*1.0) / totalGeneratedWSMs_app1);
    recordScalar("aPDR_app2", totalGeneratedWSMs_app2 == 0? 0 : (totalReceivedWSMs_app2*1.0) / totalGeneratedWSMs_app2);
}

void MyVeinsRSUApp::onBSM(DemoSafetyMessage* bsm)
{
    MyBaseApp::onBSM(bsm);
    //this->stopService();
    // Your application has received a beacon message from another car or RSU
    // code for handling the message goes here

}

void MyVeinsRSUApp::onWSM(BaseFrame1609_4* wsm)
{
    simtime_t pktdelay = simTime() - wsm->getCreationTime();
    emit(pktDelaySignal, pktdelay.dbl());
    emit(receivedPktGenTimeSignal, (wsm->getCreationTime()).dbl());
    emit(receivedPktSendTimeSignal, wsm->getSentTime().dbl());
    
    // Overall statistics
    totalPacketsDelay = totalPacketsDelay + pktdelay;
    totalReveivedWSMs++;
    
    // Separate statistics by User Priority (Lab 2 Part 1.3)
    // Classify packet by user priority to determine which app sent it
    int userPriority = wsm->getUserPriority();
    
    if (userPriority == UP1) {
        totalReceivedWSMs_app1++;
        totalPacketsDelay_app1 = totalPacketsDelay_app1 + pktdelay;
    } else if (userPriority == UP2) {
        totalReceivedWSMs_app2++;
        totalPacketsDelay_app2 = totalPacketsDelay_app2 + pktdelay;
    }
    
    MyBaseApp::onWSM(wsm);
}

void MyVeinsRSUApp::onWSA(DemoServiceAdvertisment* wsa)
{
    MyBaseApp::onWSA(wsa);
    // Your application has received a service advertisement from another car or RSU
    // code for handling the message goes here, see TraciDemo11p.cc for examples
}

void MyVeinsRSUApp::receiveSignal(cComponent* source, simsignal_t signalID,  bool obj, cObject* details)
{
    if (signalID == MyMac1609_4::sigCarPktSent)
    {
        total_sent_pkts_byAllCars++;
    }
}

void MyVeinsRSUApp::receiveSignal(cComponent* source, simsignal_t signalID,  double value, cObject* details)
{
    if (signalID == MyVeinsCarApp::generatedPktSignal)
    {
        // App1 generated a packet
        totalGeneratedWSMs_app1++;
    }
    else if (signalID == MyVeinsCarApp::generatedPkt_app2_Signal)
    {
        // App2 generated a packet
        totalGeneratedWSMs_app2++;
    }
}

