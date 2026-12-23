import FWCore.ParameterSet.Config as cms

#Link to datacards:
#refering to https://cms-pdmv-prod.web.cern.ch/mcm/requests?prepid=BTV-Run3Summer23GS-00059&page=0&shown=262271
from Configuration.Generator.Pythia8CommonSettings_cfi import *
from Configuration.Generator.MCTunesRun3ECM13p6TeV.PythiaCP5Settings_cfi import *
from Configuration.Generator.PSweightsPythia.PythiaPSweightsSettings_cfi import *

generator = cms.EDFilter("Pythia8GeneratorFilter",
    maxEventsToPrint = cms.untracked.int32(1),
    pythiaPylistVerbosity = cms.untracked.int32(1),
    filterEfficiency = cms.untracked.double(1.0),
    pythiaHepMCVerbosity = cms.untracked.bool(False),
    comEnergy = cms.double(13600.),
    RandomizedParameters = cms.VPSet(),
)

import numpy as np

def pset(mx, mh, weight):
    return cms.PSet(
            ConfigWeight = cms.double(weight),
            GridpackPath =  cms.string('instMG://BulkGravitonToHH/MG5_aMC_v2.9.18/%.0f:%.0f' % (mx, mh)),
            ConfigDescription = cms.string('BulkGravitonToHH_MX%.0f_MH%.0f' % (mx, mh)),
            PythiaParameters = cms.PSet(
                pythia8CommonSettingsBlock,
                pythia8CP5SettingsBlock,
                pythia8PSweightsSettingsBlock,
                processParameters = cms.vstring('25:onMode = off',
                                                '25:oneChannel = 1 0.11250 100 5 -5',
                                                '25:addChannel = 1 0.11250 100 4 -4',
                                                '25:addChannel = 1 0.11250 100 3 -3',
                                                '25:addChannel = 1 0.05625 100 2 -2',
                                                '25:addChannel = 1 0.05625 100 1 -1',
                                                '25:addChannel = 1 0.11250 100 5 -3',    # Add H->bsbar
                                                '25:addChannel = 1 0.11250 100 21 21',
                                                '25:addChannel = 1 0.10000 100 11 -11',
                                                '25:addChannel = 1 0.10000 100 13 -13',
                                                '25:addChannel = 1 0.12500 100 15 -15',
                                                'ResonanceDecayFilter:filter = on'
                ),
                parameterSets = cms.vstring('pythia8CommonSettings',
                                            'pythia8CP5Settings',
                                            'pythia8PSweightsSettings',
                                            'processParameters',
		        )
            )
        )

# append low-mass points

def add_window(masses, p_lo, p_hi, share, n=24):
    """mX points flat in the Higgs momentum p (in the X rest frame); `share` of all events goes to this window"""
    for mh in masses:
        for p in np.linspace(p_lo, p_hi, n):
            mx = 2 * np.sqrt(mh**2 + p**2)
            generator.RandomizedParameters.append(pset(mx, mh, share / len(masses) / n))

low_m = [15, 20, 25, 30, 40, 50, 60, 70, 80, 90, 100, 110, 120, 130, 140, 150]
add_window(low_m, 100, 220, 0.7)
add_window(range(160, 310, 10), 200, 340, 0.3)
