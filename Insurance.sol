// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

contract Insurance {

    // =========================
    // 🔹 EVENTS
    // =========================
    event PolicyCreated(address indexed user, uint premium);
    
    event ClaimSubmitted(
        uint indexed id,
        address indexed user,
        uint amount,
        uint age,
        uint carAge,
        uint delayDays
    );

    event FraudChecked(
        uint indexed id,
        uint riskScore,
        bool approved
    );

    // =========================
    // 🔹 STRUCTS
    // =========================
    struct Policy {
        address user;
        uint premium;
        bool active;
    }

    struct Claim {
        uint id;
        address user;
        uint amount;
        uint riskScore;
        bool approved;
        bool paid;
    }

    // =========================
    // 🔹 STORAGE
    // =========================
    mapping(address => Policy) public policies;
    mapping(uint => Claim) public claims;

    uint public claimCount;

    // =========================
    // 🔹 POLICY MANAGEMENT
    // =========================
    function createPolicy(uint _premium) public {
        require(!policies[msg.sender].active, "Policy already exists");

        policies[msg.sender] = Policy({
            user: msg.sender,
            premium: _premium,
            active: true
        });

        emit PolicyCreated(msg.sender, _premium);
    }

    function hasActivePolicy(address _user) public view returns (bool) {
        return policies[_user].active;
    }

    // =========================
    // 🔹 CLAIM SUBMISSION
    // =========================
    function submitClaim(
        uint _amount,
        uint _age,
        uint _carAge,
        uint _delayDays
    ) public {
        require(policies[msg.sender].active, "No active policy");

        claimCount++;

        claims[claimCount] = Claim({
            id: claimCount,
            user: msg.sender,
            amount: _amount,
            riskScore: 0,
            approved: false,
            paid: false
        });

        emit ClaimSubmitted(
            claimCount,
            msg.sender,
            _amount,
            _age,
            _carAge,
            _delayDays
        );
    }

    // =========================
    // 🔹 FRAUD RESULT (FROM AI)
    // =========================
    function fulfillFraudCheck(uint _id, uint _riskScore) public {
        require(_id > 0 && _id <= claimCount, "Invalid claim ID");

        Claim storage claim = claims[_id];

        claim.riskScore = _riskScore;

        // 🔥 Decision logic (aligned with your listener)
        if (_riskScore < 30) {
            claim.approved = true;
            claim.paid = true;
        } else {
            claim.approved = false;
            claim.paid = false;
        }

        emit FraudChecked(_id, _riskScore, claim.approved);
    }

    // =========================
    // 🔹 VIEW FUNCTIONS
    // =========================
    function getClaim(uint _id) public view returns (Claim memory) {
        return claims[_id];
    }
}