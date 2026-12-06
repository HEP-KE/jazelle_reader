# python/jazelle_cython.pxd
#
# This is the "header" file for Cython. It declares the C++
# API that we want to access.

from libcpp.string cimport string
from libcpp.string_view cimport string_view
from libcpp.memory cimport unique_ptr
from libcpp.optional cimport optional
from libc.stdint cimport int16_t, int32_t, int64_t, uint8_t, uint16_t, uint32_t
from libcpp.chrono cimport system_clock, time_point
from libcpp.vector cimport vector
from libcpp.utility cimport pair
from libcpp.unordered_map cimport unordered_map

cdef extern from "jazelle/Family.hpp" namespace "jazelle":
    
    cdef cppclass CppIFamily "jazelle::IFamily":
        size_t size()
        string_view name()
        CppBank* at(size_t index)
        CppBank* find(int32_t id)

    cdef cppclass CppFamily "jazelle::Family"[T](CppIFamily):
        #T* at(size_t index)
        T* find(int32_t id)
        T* add(int32_t id)
        void clear()

# --- Utility Structs (from banks/*.hpp) ---

cdef extern from "jazelle/banks/PIDVEC.hpp" namespace "jazelle":
    cdef cppclass CppPIDVEC "jazelle::PIDVEC":
        CppPIDVEC()
        float e, mu, pi, k, p

cdef extern from "jazelle/banks/CRIDHYP.hpp" namespace "jazelle":
    cdef cppclass CppCRIDHYP "jazelle::CRIDHYP":
        CppCRIDHYP()
        bint m_full
        int16_t rc, nhits
        int32_t besthyp
        int16_t nhexp, nhfnd, nhbkg, mskphot
        optional[CppPIDVEC] llik

cdef extern from "jazelle/PHMTOC.hpp" namespace "jazelle":
    cdef cppclass CppPHMTOC "jazelle::PHMTOC":
        CppPHMTOC()
        float   m_version
        int32_t m_nMcPart
        int32_t m_nPhPSum
        int32_t m_nPhChrg
        int32_t m_nPhKlus
        int32_t m_nPhKTrk
        int32_t m_nPhWic
        int32_t m_nPhWMC
        int32_t m_nPhCrid
        int32_t m_nPhPoint
        int32_t m_nMcPnt
        int32_t m_nPhKMC1
        int32_t m_nPhKChrg
        int32_t m_nPhBm
        int32_t m_nPhEvCl
        int32_t m_nMcBeam
        int32_t m_nPhKElId
        int32_t m_nPhVxOv

# --- Bank Structs (from banks/*.hpp) ---
# We must declare all bank structs we want to wrap.

cdef extern from "jazelle/Bank.hpp" namespace "jazelle":
    cdef cppclass CppBank "jazelle::Bank":
        CppBank(int32_t)
        int32_t getId()

cdef extern from "jazelle/banks/IEVENTH.hpp" namespace "jazelle":
    cdef cppclass CppIEVENTH "jazelle::IEVENTH"(CppBank):
        CppIEVENTH()
        int32_t header, run, event, evttype, trigger
        float weight
        system_clock.time_point evttime

cdef extern from "jazelle/banks/MCHEAD.hpp" namespace "jazelle":
    cdef cppclass CppMCHEAD "jazelle::MCHEAD"(CppBank):
        CppMCHEAD(int32_t)
        int32_t ntot, origin
        float ipx, ipy, ipz

cdef extern from "jazelle/banks/MCPART.hpp" namespace "jazelle":
    cdef cppclass CppMCPART "jazelle::MCPART"(CppBank):
        CppMCPART(int32_t)
        float px, py, pz
        float xt_x, xt_y, xt_z
        float e, charge
        int32_t ptype, origin, parent_id

cdef extern from "jazelle/banks/MCPNT.hpp" namespace "jazelle":
    cdef cppclass CppMCPNT "jazelle::MCPNT"(CppBank):
        CppMCPNT(int32_t)
        int32_t mcpart_id
        int32_t phpoint_id
        int32_t reason
        int32_t nhits
        float   econtrib

cdef extern from "jazelle/banks/PHPSUM.hpp" namespace "jazelle":
    cdef cppclass CppPHPSUM "jazelle::PHPSUM"(CppBank):
        CppPHPSUM(int32_t)
        float px, py, pz, x, y, z, charge
        int32_t status
        double getPTot()

cdef extern from "jazelle/banks/PHCHRG.hpp" namespace "jazelle":
    cdef cppclass CppPHCHRG "jazelle::PHCHRG"(CppBank):
        CppPHCHRG(int32_t)
        float hlxpar[6]
        float dhlxpar[15]
        float bnorm, impact, b3norm, impact3
        int16_t charge, smwstat
        int32_t status
        float tkpar0
        float tkpar[5]
        float dtkpar[15]
        float length, chi2dt
        int16_t imc, ndfdt, nhit, nhite, nhitp, nmisht, nwrght, nhitv
        float chi2, chi2v
        int32_t vxdhit
        int16_t mustat, estat
        int32_t dedx

cdef extern from "jazelle/banks/PHKLUS.hpp" namespace "jazelle":
    cdef cppclass CppPHKLUS "jazelle::PHKLUS"(CppBank):
        CppPHKLUS(int32_t)
        int32_t status, nhit2, nhit3
        float eraw, cth, wcth, phi, wphi
        float elayer[8]
        float cth2, wcth2, phi2, whphi2
        float cth3, wcth3, phi3, wphi3

cdef extern from "jazelle/banks/PHWIC.hpp" namespace "jazelle":
    cdef cppclass CppPHWIC "jazelle::PHWIC"(CppBank):
        CppPHWIC(int32_t)
        int16_t idstat, nhit, nhit45, npat, nhitpat, syshit
        float qpinit, t1, t2, t3
        int32_t hitmiss
        float itrlen
        int16_t nlayexp, nlaybey
        float missprob
        int32_t phwicid, hitsused
        int16_t nhitshar, nother
        float pref1[3]
        float pfit[4]
        float dpfit[10]
        float chi2
        int16_t ndf, punfit
        float matchChi2
        int16_t matchNdf

cdef extern from "jazelle/banks/PHCRID.hpp" namespace "jazelle":
    cdef cppclass CppPHCRID "jazelle::PHCRID"(CppBank):
        CppPHCRID(int32_t)
        int32_t ctlword
        float norm
        int16_t rc, geom, trkp, nhits
        CppCRIDHYP liq, gas
        CppPIDVEC llik

cdef extern from "jazelle/banks/PHKTRK.hpp" namespace "jazelle":
    cdef cppclass CppPHKTRK "jazelle::PHKTRK"(CppBank):
        CppPHKTRK(int32_t)
        pass # Stub bank

cdef extern from "jazelle/banks/PHKELID.hpp" namespace "jazelle":
    cdef cppclass CppPHKELID "jazelle::PHKELID"(CppBank):
        CppPHKELID(int32_t)
        CppPHCHRG* phchrg # The linked bank
        int16_t idstat, prob
        float phi, theta, qp, dphi, dtheta, dqp
        float tphi, ttheta, isolat, em1, em12, dem12, had1
        float emphi, emtheta, phiwid, thewid
        float em1x1, em2x2a, em2x2b, em3x3a, em3x3b

cdef extern from "jazelle/banks/PHPOINT.hpp" namespace "jazelle":
    cdef cppclass CppPHPOINT "jazelle::PHPOINT"(CppBank):
        CppPHPOINT(int32_t)
        int32_t phpsum_id, phchrg_id, phklus_id, phkelid_id, phwic_id, phcrid_id

cdef extern from "jazelle/banks/PHKCHRG.hpp" namespace "jazelle":
    cdef cppclass CppPHKCHRG "jazelle::PHKCHRG"(CppBank):
        CppPHKCHRG(int32_t)
        int32_t phchrg_id, phklus_id
        float match_probability, polar_pull, azimuthal_pull

cdef extern from "jazelle/banks/PHKMC1.hpp" namespace "jazelle":
    cdef cppclass CppPHKMC1 "jazelle::PHKMC1"(CppBank):
        CppPHKMC1(int32_t)
        int32_t mcpart_id, phklus_id
        float e, x, y, z

cdef extern from "jazelle/banks/PHBM.hpp" namespace "jazelle":
    cdef cppclass CppPHBM "jazelle::PHBM"(CppBank):
        CppPHBM(int32_t)
        float ecm, decm
        float pos[3]
        float dpos[6]
        float pol, dpol, pol_dt

cdef extern from "jazelle/banks/PHEVCL.hpp" namespace "jazelle":
    cdef cppclass CppPHEVCL "jazelle::PHEVCL"(CppBank):
        CppPHEVCL(int32_t)
        int32_t word_32, word_36
        uint32_t evtclass
        uint16_t vxdstat, cdcstat, crdstat
        uint16_t word_66, word_68, word_70

cdef extern from "jazelle/banks/MCBEAM.hpp" namespace "jazelle":
    cdef cppclass CppMCBEAM "jazelle::MCBEAM"(CppBank):
        CppMCBEAM(int32_t)
        float ip_x, ip_y, ip_z
        float pz_total, e_total, ecm
        float beam1_pz, beam1_e, beam2_pz, beam2_e
        float helicity

cdef extern from "jazelle/banks/PHVXOV.hpp" namespace "jazelle":
    cdef cppclass CppPHVXOV "jazelle::PHVXOV"(CppBank):
        CppPHVXOV(int32_t)
        int32_t n_hits, phchrg_id

    cdef cppclass CppPHVXOVHIT "jazelle::PHVXOVHIT"(CppBank):
        CppPHVXOVHIT(int32_t)
        int32_t phvxov_id
        int16_t ccd
        int32_t mcpart_id
        int16_t n_pixels, pulse_height
        float x, y, z, u, v, w
        float var_xx, var_yy, var_zz, sigma_u, sigma_v
        float u_true, v_true, w_true

cdef extern from "jazelle/banks/PHWMC.hpp" namespace "jazelle":
    cdef cppclass CppPHWMC "jazelle::PHWMC"(CppBank):
        CppPHWMC(int32_t)
        int32_t word1, phwic_id, total_hits, n_pairs

    cdef cppclass CppPHWMCPAIR "jazelle::PHWMCPAIR"(CppBank):
        CppPHWMCPAIR(int32_t)
        int32_t phwmc_id
        uint16_t contribution_code, n_hits
        int32_t mcpart_id

# --- Main Event Container ---

cdef extern from "jazelle/RecordStatus.hpp" namespace "jazelle":
    cdef cppclass CppRecordStatus "jazelle::RecordStatus":
        int32_t unread_bytes
        int32_t nonzero_skipped_bytes
        int32_t first_nonzero_offset
        bint complete()

cdef extern from "jazelle/JazelleEvent.hpp" namespace "jazelle":
    cdef cppclass CppJazelleEvent "jazelle::JazelleEvent":
        
        CppJazelleEvent() except +
        CppJazelleEvent(CppJazelleEvent&) except + # Copy constructor
        void clear()
        CppIEVENTH ieventh
        CppRecordStatus status

        CppFamily[T]& get[T]()      

        CppBank* add(string, int32_t) except +

        CppIFamily* getFamily(string) except +

        vector[CppIFamily*] getFamilies()

cdef extern from "jazelle/JazelleEvent.hpp" namespace "jazelle::JazelleEvent":
    vector[string_view] getKnownBankNames() except +

# --- Main File Reader ---

cdef extern from "jazelle/JazelleFile.hpp" namespace "jazelle":
    cdef cppclass CppFamilyExtent "jazelle::FamilyExtent":
        string  name
        int32_t start
        int32_t end
        int32_t count

    cdef cppclass CppWalkReport "jazelle::WalkReport":
        vector[CppFamilyExtent] families
        int32_t end_offset
        int32_t buffer_size
        string  error

    cdef cppclass CppRecordHeader "jazelle::RecordHeader":
        int32_t recno, t1, t2, target
        string  recordType
        int32_t p1, p2
        string  format
        string  context
        int32_t tocrec, datrec, tocsiz, datsiz
        int32_t tocoff1, tocoff2, tocoff3, datoff
        string  segname
        string  usrnam
        int32_t usroff
        int32_t lrecflgs

    cdef cppclass CppJazelleFile "jazelle::JazelleFile":  # Note the quoted name
        CppJazelleFile(string& filepath) except +
        bint nextRecord(CppJazelleEvent& event) except +
        bint readEvent(int32_t index, CppJazelleEvent& event) except +
        int32_t getTotalEvents() except +
        string getFileName()
        system_clock.time_point getCreationDate()
        system_clock.time_point getModifiedDate()
        string getLastRecordType()
        string getLastFormat()
        void rewind() except +

        void setStrict(bint strict)
        bint isStrict()

        bint hasToc() except +
        CppPHMTOC getToc() except +

        vector[uint8_t] dumpBinary(int32_t start_offset,
                                   int32_t end_offset) except +
        string formatBinary(int32_t start_offset,
                            int32_t end_offset) except +

        bint loadEventBuffer() except +
        bint loadEventBuffer(int32_t index) except +

        unordered_map[string, int32_t] getBankFamilyOffsets() except +
        int32_t getBankFamilyOffset(const string& familyName) except +
        CppWalkReport getWalkReport() except +
        CppRecordHeader getRecordHeader() except +

        vector[uint8_t] dumpTocBytes() except +
        string          formatTocBytes() except +
        int32_t         getDeclaredTocSize() except +

        vector[CppJazelleEvent] readEventsBatch(
            int32_t start_idx,
            int32_t count,
            size_t num_threads,
            int32_t step
        ) except +

cdef extern from "DataBuffer.hpp" namespace "jazelle":
    cdef cppclass CppDataBuffer "jazelle::DataBuffer":
        CppDataBuffer()
        void setData(const uint8_t[:] data)
        int32_t readInt(int32_t offset) except +
        float readFloat(int32_t offset) except +
        size_t size()