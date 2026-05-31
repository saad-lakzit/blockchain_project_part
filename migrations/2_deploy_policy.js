const SDNPolicy = artifacts.require("SDNPolicy");

module.exports = function(deployer) {
  deployer.deploy(SDNPolicy).then(function(instance) {
    console.log("✅ SDNPolicy déployé à:", instance.address);
  });
};
