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

package veins2;

import veins2.MyBaseApp;
//
// network description file for your Veins Application. Add parameters here
//
simple MyVeinsCarApp extends MyBaseApp
{
    parameters:
    @class(veins::MyVeinsCarApp);
    string appName = default("My first Veins App!");
    // Lab 2: Dual application parameters
    // App1 parameters
    double avg_wsmInterval = default(2500us) @unit(us);  // 400 msg/sec = 2500us interval
    volatile double wsmInterval = exponential(avg_wsmInterval) @unit(us);
    int UP1 = default(0);  // User Priority for App1 (0-7)
    
    // App2 parameters
    double avg_wsmInterval_app2 = default(2500us) @unit(us);  // 400 msg/sec = 2500us interval
    volatile double wsmInterval_app2 = exponential(avg_wsmInterval_app2) @unit(us);
    int UP2 = default(1);  // User Priority for App2 (0-7)
    
    @signal[MyVeinsCarApp_app_sigPktGenTime](type=double);
    @signal[MyVeinsCarApp_app2_sigPktGenTime](type=double);
}
